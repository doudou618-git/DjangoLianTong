from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from liantong import models
from liantong.services.bill_service import BillService
import logging

logger = logging.getLogger('liantong')


@shared_task(bind=True, max_retries=3)
def send_overdue_notification(self, user_id):
    """发送欠费通知邮件"""
    try:
        user = models.UserTable.objects.get(id=user_id)

        subject = '【联通】话费欠费通知'
        message = f'''
        尊敬的用户 {user.name}：
        
        您的手机号码 {user.phone} 当前已欠费。
        欠费金额：请登录后查看账单
        请及时缴费，以免影响正常使用。
        
        中国联通
        '''

        # 如果有邮箱则发送邮件
        if hasattr(user, 'email') and user.email:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

        logger.info(f"欠费通知发送成功: user_id={user_id}")
        return True

    except Exception as exc:
        logger.error(f"欠费通知发送失败: user_id={user_id}, error={str(exc)}")
        raise self.retry(exc=exc, countdown=60 * 5)  # 5分钟后重试


@shared_task
def send_overdue_notifications():
    """批量发送欠费通知（定时任务）"""
    overdue_users = models.UserTable.objects.filter(status=models.UserStatus.OVERDUE)

    count = 0
    for user in overdue_users:
        send_overdue_notification.delay(user.id)
        count += 1

    logger.info(f"欠费通知任务完成: 发送{count}条")
    return count


@shared_task
def generate_monthly_bills():
    """每月自动生成账单（定时任务）"""
    from django.utils import timezone
    month = timezone.now().strftime('%Y-%m')

    result = BillService.generate_monthly_bills(month)

    logger.info(f"月度账单生成任务完成: {result}")
    return result


@shared_task
def cleanup_expired_data():
    """清理过期数据（可选的维护任务）"""
    # 例如：删除一年前的已缴费账单记录
    from django.utils import timezone
    from datetime import timedelta

    one_year_ago = timezone.now() - timedelta(days=365)
    deleted_count = models.Bill.objects.filter(
        status=2,
        paid_at__lt=one_year_ago
    ).delete()[0]

    logger.info(f"清理过期数据完成: 删除{deleted_count}条记录")
    return deleted_count
