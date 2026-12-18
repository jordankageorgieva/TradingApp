from django.shortcuts import render

# Create your views here.

from rest_framework.generics import ListCreateAPIView, RetrieveAPIView

from accounts.permissions import IsAdminOrTraderReadOnly
from portfolios.pagination import PortfolioPagination
from transactions.models import Transaction
from transactions.serializers import (
    TransactionSerializer,
    TransactionCreateSerializer,
)


def get_transaction_queryset(user):
    queryset = Transaction.objects.select_related('portfolio')

    if user.groups.filter(name='Admin').exists():
        return queryset

    return queryset.filter(portfolio__user=user)


class TransactionListAPIView(ListCreateAPIView):
    permission_classes = [IsAdminOrTraderReadOnly]
    pagination_class = PortfolioPagination

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Transaction.objects.none()

        return get_transaction_queryset(self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TransactionCreateSerializer

        return TransactionSerializer


class TransactionDetailAPIView(RetrieveAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [IsAdminOrTraderReadOnly]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Transaction.objects.none()

        return get_transaction_queryset(self.request.user)
