from django.urls import path, include
from rest_framework.routers import DefaultRouter
from liantong.api.viewsets import (
    PackageViewSet,
    StoreViewSet,
    UserViewSet,
    BillViewSet
)
from liantong.api.auth_views import CustomTokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView

router = DefaultRouter()
router.register(r'packages', PackageViewSet, basename='package')
router.register(r'stores', StoreViewSet, basename='store')
router.register(r'users', UserViewSet, basename='user')
router.register(r'bills', BillViewSet, basename='bill')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
