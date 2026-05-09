"""
URL configuration for DjangoLianTong project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin as django_admin
from django.urls import path , include
from liantong.views import liantong_admin , store ,package , login, user  , bill

from liantong.api import urls as api_urls
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

# Swagger文档配置
schema_view = get_schema_view(
    openapi.Info(
        title="联通营业厅管理系统 API",
        default_version='v1',
        description="联通营业厅业务管理系统API文档",
        terms_of_service="https://www.example.com/terms/",
        contact=openapi.Contact(email="contact@example.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
# path('admin/', django_admin.site.urls),

#管理员管理
    path('admin/list/', liantong_admin.admin_list),
    path('admin/add/', liantong_admin.admin_add),

    path('admin/<int:nid>/edit/', liantong_admin.admin_edit),
    path('admin/<int:nid>/delete/', liantong_admin.admin_delete),
    path('admin/<int:nid>/reset/', liantong_admin.admin_reset),

#联通营业厅
    path('store/list/', store.store_list),
    path('store/add/', store.store_add),
    path('store/<int:nid>/edit/', store.store_edit),
path('store/<int:nid>/delete/', store.store_delete),


    #联通套餐表
    path('package/list/', package.package_list),
    path('package/add/', package.package_add),
    path('package/<int:nid>/edit/', package.package_edit),
    path('package/<int:nid>/delete/', package.package_delete),


    #登录 注销 图片验证码
    path('login/', login.login),
    path('image/code/', login.image_code),
    path('logout/', login.logout),

    #用户表
    path('user/list/', user.user_list),
    path('user/add/', user.user_add),
path('user/<int:nid>/edit/', user.user_edit),
    path('user/<int:nid>/delete/', user.user_delete),
path('user/<int:nid>/toggle_status/', user.user_toggle_status),

#账单
    path('bill/list/', bill.bill_list),
path('bill/add/',bill.bill_add),
path('bill/<int:nid>/edit/', bill.bill_edit),
path('bill/<int:nid>/delete/', bill.bill_delete),

# API路由
    path('api/', include(api_urls)),

# API文档
    path('api/docs/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('api/redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]
