from django.shortcuts import render
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from trading.models import Trade
from trading.serializers import TradeSerializer


# Create your views here.
@extend_schema(
    parameters=[
        OpenApiParameter(
            name='status',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Filter trades by status: OPEN or CLOSED'
        ),
        OpenApiParameter(
            name='side',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Filter trades by side: BUY or SELL'
        )
    ]
)
class TradeListAPIView(ListAPIView):
    serializer_class = TradeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Trade.objects.none()

        queryset = Trade.objects.filter(
            portfolio__user=self.request.user
        )

        status = self.request.query_params.get('status')

        if status:
            queryset = queryset.filter(status=status.upper())

        side = self.request.query_params.get('side')

        if side:
            queryset = queryset.filter(side=side.upper())

        return queryset