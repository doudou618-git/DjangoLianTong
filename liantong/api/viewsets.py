from rest_framework import viewsets, status, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.core.cache import cache
from django.utils import timezone
from datetime import datetime
import logging

from liantong import models
from liantong.api.serializers import (
    UserSerializer,
    PackageSerializer,
    StoreSerializer,
    BillSerializer,
    UserStatisticsSerializer,
    BillStatisticsSerializer
)
from liantong.services.user_service import UserService
from liantong.services.bill_service import BillService

logger = logging.getLogger('liantong')


class PackageViewSet(viewsets.ModelViewSet):
    """套餐API视图集"""
    queryset = models.Package.objects.all()
    serializer_class = PackageSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ['name']
    ordering_fields = ['price', 'flow', 'call_time']

    def list(self, request, *args, **kwargs):
        # 使用缓存
        cache_key = 'api:package_list'
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        response = super().list(request, *args, **kwargs)
        cache.set(cache_key, response.data, timeout=300)  # 缓存5分钟

        return response


class StoreViewSet(viewsets.ModelViewSet):
    """营业厅API视图集"""
    queryset = models.Store.objects.select_related('user').all()
    serializer_class = StoreSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [SearchFilter]
    search_fields = ['name', 'address']


class UserViewSet(viewsets.ModelViewSet):
    """用户API视图集"""
    queryset = models.UserTable.objects.select_related('package', 'store').all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'package', 'store']
    search_fields = ['name', 'phone', 'id_card']
    ordering_fields = ['created_at', 'balance', 'opening_data']

    def get_queryset(self):
        queryset = super().get_queryset()
        # 根据查询参数过滤
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)
        return queryset

    @action(detail=True, methods=['post'])
    def toggle_status(self, request, pk=None):
        """切换用户欠费状态"""
        user = self.get_object()
        old_status = user.status
        user.status = models.UserStatus.OVERDUE if user.status == models.UserStatus.ACTIVE else models.UserStatus.ACTIVE
        user.save(update_fields=['status'])

        logger.info(f"用户状态变更: user_id={user.id}, {old_status} -> {user.status}")

        # 清除缓存
        cache.delete_pattern('api:user_*')

        return Response({
            'status': 'success',
            'new_status': user.status,
            'new_status_display': user.get_status_display()
        })

    @action(detail=True, methods=['post'])
    def recharge(self, request, pk=None):
        """用户充值"""
        user = self.get_object()
        amount = request.data.get('amount')

        if not amount or amount <= 0:
            return Response(
                {'error': '充值金额必须大于0'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.balance += int(amount)
        user.save(update_fields=['balance'])

        logger.info(f"用户充值: user_id={user.id}, amount={amount}")

        return Response({
            'status': 'success',
            'new_balance': user.balance
        })

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """获取用户统计数据"""
        cache_key = 'api:user_statistics'
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        total = models.UserTable.objects.count()
        active = models.UserTable.objects.filter(status=models.UserStatus.ACTIVE).count()
        overdue = models.UserTable.objects.filter(status=models.UserStatus.OVERDUE).count()
        total_balance = models.UserTable.objects.aggregate(
            total_balance=models.Sum('balance')
        )['total_balance'] or 0

        data = {
            'total': total,
            'active': active,
            'overdue': overdue,
            'total_balance': total_balance
        }

        cache.set(cache_key, data, timeout=60)  # 缓存1分钟

        return Response(data)

    @action(detail=False, methods=['get'])
    def export(self, request):
        """导出用户数据为Excel"""
        from liantong.utils.excel import export_users_to_excel
        from django.http import HttpResponse

        queryset = self.filter_queryset(self.get_queryset())
        excel_file = export_users_to_excel(queryset)

        response = HttpResponse(
            excel_file.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = f'attachment; filename=users_{datetime.now().strftime("%Y%m%d")}.xlsx'
        return response


class BillViewSet(viewsets.ModelViewSet):
    """账单API视图集"""
    queryset = models.Bill.objects.select_related('user').all()
    serializer_class = BillSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'month']
    search_fields = ['user__name', 'user__phone']
    ordering_fields = ['month', 'money', 'created_at']

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        """缴费"""
        bill = self.get_object()

        if bill.status == 2:
            return Response(
                {'error': '账单已缴费'},
                status=status.HTTP_400_BAD_REQUEST
            )

        bill.status = 2
        bill.paid_at = timezone.now()
        bill.save(update_fields=['status', 'paid_at'])

        # 更新用户状态为未欠费
        bill.user.status = models.UserStatus.ACTIVE
        bill.user.save(update_fields=['status'])

        logger.info(f"账单缴费: bill_id={bill.id}, user_id={bill.user.id}")

        # 清除缓存
        cache.delete_pattern('api:bill_*')

        return Response({'status': 'success'})

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """获取账单统计数据"""
        cache_key = 'api:bill_statistics'
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        total_bills = models.Bill.objects.count()
        unpaid_bills = models.Bill.objects.filter(status=1).count()
        paid_bills = models.Bill.objects.filter(status=2).count()
        total_amount = models.Bill.objects.aggregate(
            total_amount=models.Sum('money')
        )['total_amount'] or 0

        data = {
            'total_bills': total_bills,
            'unpaid_bills': unpaid_bills,
            'paid_bills': paid_bills,
            'total_amount': total_amount
        }

        cache.set(cache_key, data, timeout=60)

        return Response(data)

    @action(detail=False, methods=['post'])
    def generate_monthly(self, request):
        """手动触发月度账单生成"""
        from liantong.tasks import generate_monthly_bills

        task = generate_monthly_bills.delay()

        return Response({
            'status': 'success',
            'task_id': task.id,
            'message': '账单生成任务已启动'
        })
