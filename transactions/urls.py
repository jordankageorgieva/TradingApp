
from django.urls import path

from transactions.views import (
    TransactionListAPIView,
    TransactionDetailAPIView,
)

urlpatterns = [
    path('', TransactionListAPIView.as_view(), name='transaction-list'),
    path('<int:pk>/', TransactionDetailAPIView.as_view(), name='transaction-detail'),
]
