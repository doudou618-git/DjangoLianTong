from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from liantong import models
from django.contrib.auth.hashers import check_password
import logging

logger = logging.getLogger('liantong')


class CustomTokenObtainPairView(TokenObtainPairView):
    """自定义JWT登录视图"""
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response(
                {'error': '用户名和密码不能为空'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            admin = models.Admin.objects.get(username=username)

            if not admin.is_active:
                return Response(
                    {'error': '账户已被禁用'},
                    status=status.HTTP_403_FORBIDDEN
                )

            if not admin.check_password(password):
                return Response(
                    {'error': '用户名或密码错误'},
                    status=status.HTTP_401_UNAUTHORIZED
                )

            # 更新最后登录时间
            from django.utils import timezone
            admin.last_login = timezone.now()
            admin.save(update_fields=['last_login'])

            logger.info(f"管理员登录成功: username={username}")

        except models.Admin.DoesNotExist:
            logger.warning(f"登录失败: 用户不存在 username={username}")
            return Response(
                {'error': '用户名或密码错误'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # 调用父类方法生成token
        response = super().post(request, *args, **kwargs)

        # 添加额外信息
        response.data['username'] = username
        response.data['message'] = '登录成功'

        return response
