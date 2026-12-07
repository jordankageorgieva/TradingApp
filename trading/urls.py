from django.urls import path

from trading.views import TradeListAPIView, TradeDetailAPIView

urlpatterns = [
    path('', TradeListAPIView.as_view(), name='trade-list'),
    path('<int:pk>/', TradeDetailAPIView.as_view(), name='trade-detail'),
]