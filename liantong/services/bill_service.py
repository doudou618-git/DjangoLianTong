from liantong import models
from django.utils import timezone
from datetime import datetime
import logging

logger = logging.getLogger('liantong')


class BillService:
    """账单业务逻辑服务"""

    @staticmethod
    def calculate_bill_amount(user):
        """计算用户账单金额（基于套餐价格）"""
        return user.package.price

    @staticmethod
    def generate_bill_for_user(user, month=None):
        """为单个用户生成账单"""
        if month is None:
            month = timezone.now().strftime('%Y-%m')

        # 检查是否已存在
        if models.Bill.objects.filter(user=user, month=month).exists():
            logger.warning(f"账单已存在: user_id={user.id}, month={month}")
            return None

        amount = BillService.calculate_bill_amount(user)

        bill = models.Bill.objects.create(
            user=user,
            month=month,
            money=amount,
            status=1
        )

        logger.info(f"账单生成成功: bill_id={bill.id}, user_id={user.id}, amount={amount}")

        return bill

    @staticmethod
    def generate_monthly_bills(month=None):
        """为所有用户生成月度账单"""
        if month is None:
            month = timezone.now().strftime('%Y-%m')

        users = models.UserTable.objects.all()
        created_count = 0
        skipped_count = 0

        for user in users:
            bill = BillService.generate_bill_for_user(user, month)
            if bill:
                created_count += 1
            else:
                skipped_count += 1

        logger.info(f"月度账单生成完成: 创建{created_count}, 跳过{skipped_count}")

        return {
            'created_count': created_count,
            'skipped_count': skipped_count
        }
