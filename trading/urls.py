from django.urls import path

from trading.views import TradeListAPIView

urlpatterns = [
    path('trades/', TradeListAPIView.as_view(), name='trade-list'),
]