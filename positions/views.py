from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)

from accounts.permissions import IsAdminOrTraderReadOnly
from portfolios.pagination import PortfolioPagination
from positions.models import Position
from positions.serializers import (
    PositionSerializer,
    PositionCreateSerializer,
    PositionUpdateSerializer,
)


def get_position_queryset(user):
    if user.groups.filter(name='Admin').exists():
        return Position.objects.select_related(
            'portfolio', 'instrument'
        )

    return Position.objects.filter(
        portfolio__user=user
    ).select_related('portfolio', 'instrument')


class PositionListAPIView(ListCreateAPIView):
    serializer_class = PositionSerializer
    permission_classes = [IsAdminOrTraderReadOnly]
    pagination_class = PortfolioPagination

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Position.objects.none()

        return get_position_queryset(self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PositionCreateSerializer

        return PositionSerializer


class PositionDetailAPIView(RetrieveUpdateDestroyAPIView):
    serializer_class = PositionSerializer
    permission_classes = [IsAdminOrTraderReadOnly]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Position.objects.none()

        return get_position_queryset(self.request.user)

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return PositionUpdateSerializer

        return PositionSerializer


from django.shortcuts import render

# Create your views here.
