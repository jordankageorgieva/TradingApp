from django.urls import path

from trading.views import TradeListAPIView, TradeDetailAPIView, TradeCreateAPIView, TradeCloseAPIView, HealthCheckView, \
    TestErrorView

urlpatterns = [
    path('health/', HealthCheckView.as_view(), name='health-check'),
    path('', TradeListAPIView.as_view(), name='trade-list'),
    path('<int:pk>/', TradeDetailAPIView.as_view(), name='trade-detail'),
    path('create/', TradeCreateAPIView.as_view(), name='trade-create'),
    path('close/<int:pk>/', TradeCloseAPIView.as_view(), name='trade-close'),
]