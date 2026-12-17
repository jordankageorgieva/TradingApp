# from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
# from rest_framework.views import APIView

from portfolios.pagination import PortfolioPagination
from trading.models import Trade
from trading.serializers import TradeSerializer, TradeCreateSerializer, TradeCloseSerializer

from accounts.permissions import IsAdminOrTraderReadOnly


def get_trade_queryset(user):
    if user.groups.filter(name='Admin').exists():
        return Trade.objects.all()

    return Trade.objects.filter(portfolio__user=user)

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
        ),
        OpenApiParameter(
            name='instrument',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Filter trades by instrument ID'
        ),
        OpenApiParameter(
            name='ordering',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Order trades by opening date (opened_at), closing date (closed_at), profit/loss (profit_loss) or entry price (entry_price)'
        )
    ]
)
class TradeListAPIView(ListAPIView):
    serializer_class = TradeSerializer
    permission_classes = [IsAdminOrTraderReadOnly]
    # we use already defined pagination class for portfolios, as it is the same for trades
    pagination_class = PortfolioPagination

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Trade.objects.none()

        queryset = get_trade_queryset(self.request.user)

        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status.upper())

        side = self.request.query_params.get('side')
        if side:
            queryset = queryset.filter(side=side.upper())

        instrument = self.request.query_params.get('instrument')
        if instrument:
            queryset = queryset.filter(instrument_id=instrument)

        ordering = self.request.query_params.get('ordering')

        allowed_ordering = [
            'opened_at',
            '-opened_at',
            'closed_at',
            '-closed_at',
            'profit_loss',
            '-profit_loss',
            'entry_price',
            '-entry_price',
        ]

        if ordering in allowed_ordering:
            queryset = queryset.order_by(ordering)

        return queryset

class TradeDetailAPIView(RetrieveAPIView):
    serializer_class = TradeSerializer
    permission_classes = [IsAdminOrTraderReadOnly]
    lookup_field = 'pk'

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Trade.objects.none()

        return get_trade_queryset(self.request.user)

class TradeCreateAPIView(CreateAPIView):
    serializer_class = TradeCreateSerializer
    permission_classes = [IsAdminOrTraderReadOnly]


# def calculate_profit_loss(trade):
#     if trade.side == 'BUY':
#         difference = trade.exit_price - trade.entry_price
#     else:
#         difference = trade.entry_price - trade.exit_price
#
#     return difference * trade.quantity


# class TradeCloseAPIView(UpdateAPIView):
#     serializer_class = TradeCloseSerializer
#     permission_classes = [IsAuthenticated]
#
#     def get_queryset(self):
#         return Trade.objects.filter(
#             portfolio__user=self.request.user,
#             status='OPEN'
#         )
#
#     def perform_update(self, serializer):
#         trade = serializer.save(
#             status='CLOSED',
#             closed_at=timezone.now()
#         )
#
#         trade.profit_loss = calculate_profit_loss(trade)
#         trade.save(update_fields=['profit_loss'])

class TradeCloseAPIView(GenericAPIView):
    serializer_class = TradeCloseSerializer
    permission_classes = [IsAdminOrTraderReadOnly]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Trade.objects.none()

        return get_trade_queryset(self.request.user)

    def post(self, request, *args, **kwargs):
        trade = self.get_object()

        if trade.status == Trade.TradeStatus.CLOSED:
            return Response(
                {'detail': 'Trade is already closed.'},
                status=400
            )

        serializer = self.get_serializer( data=request.data)
        serializer.is_valid(raise_exception=True)

        trade.close(serializer.validated_data['exit_price'])

        return Response(TradeSerializer(trade).data)
