from liantong import models
from django.core.cache import cache
import logging

logger = logging.getLogger('liantong')


class UserService:
    """用户业务逻辑服务"""

    @staticmethod
    def get_user_statistics():
        """获取用户统计信息"""
        cache_key = 'service:user_stats'
        cached = cache.get(cache_key)

        if cached:
            return cached

        stats = {
            'total': models.UserTable.objects.count(),
            'active': models.UserTable.objects.filter(status=models.UserStatus.ACTIVE).count(),
            'overdue': models.UserTable.objects.filter(status=models.UserStatus.OVERDUE).count(),
        }

        cache.set(cache_key, stats, timeout=60)
        return stats

    @staticmethod
    def batch_create_users(users_data):
        """批量创建用户"""
        created_count = 0
        errors = []

        for data in users_data:
            try:
                models.UserTable.objects.create(**data)
                created_count += 1
            except Exception as e:
                errors.append({'data': data, 'error': str(e)})

        # 清除缓存
        cache.delete_pattern('api:user_*')

        logger.info(f"批量创建用户: 成功{created_count}, 失败{len(errors)}")

        return {
            'created_count': created_count,
            'errors': errors
        }
