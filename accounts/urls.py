from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, \
    TokenRefreshView, TokenBlacklistView

from accounts.views import UserCreationView, UserListAPIView

urlpatterns = [
    path('register/', UserCreationView.as_view(), name='user-register'),
    path('users/', UserListAPIView.as_view(), name='users-list'),
    path('login/', TokenObtainPairView.as_view(), name='token_obtain'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('logout/', TokenBlacklistView.as_view(), name='token_blacklist'),
]