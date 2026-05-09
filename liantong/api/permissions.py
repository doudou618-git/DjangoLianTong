# liantong/api/permissions.py
from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """只允许管理员访问"""
    message = "需要管理员权限"

    def has_permission(self, request, view):
        return request.user and hasattr(request.user, 'is_staff') and request.user.is_staff


class IsOwnerOrReadOnly(BasePermission):
    """对象所有者可修改，其他人只读"""
    message = "无权限执行此操作"

    def has_object_permission(self, request, view, obj):
        # 读取请求始终允许
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True

        # 写入请求需要是对象所有者
        if hasattr(obj, 'user'):
            return obj.user == request.user
        return False
