from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import SignUpView, TokenView, UserViewSet

router_v1 = DefaultRouter()
router_v1.register('users', UserViewSet, basename='users')

urlpatterns = [
    path('auth/signup/', SignUpView.as_view(), name='signup'),
    path('auth/token/', TokenView.as_view(), name='get_token'),
    path('', include(router_v1.urls)),
]
