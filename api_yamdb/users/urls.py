from django.urls import include, path
from rest_framework.routers import DefaultRouter

from api.views import SignUpView, TokenView, UserViewSet

router_v1 = DefaultRouter()
router_v1.register('users', UserViewSet, basename='users')

auth_patterns = [
    path('signup/', SignUpView.as_view(), name='signup'),
    path('token/', TokenView.as_view(), name='get_token'),
]

urlpatterns = [
    path('auth/', include(auth_patterns)),
    path('', include(router_v1.urls)),
]
