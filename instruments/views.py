from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status

from instruments.market_data import get_current_market_price
# Create your views here.

@extend_schema(
    parameters=[
        OpenApiParameter(
            name='symbol',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            required=True,
            description='Instrument symbol, e.g. EUR/USD',
        )
    ],
    responses={
        200: OpenApiTypes.OBJECT,
        400: OpenApiTypes.OBJECT,
        503: OpenApiTypes.OBJECT,
    },
    summary='Get current market price',
    description='Returns the current market price using Twelve Data and Redis cache.',
)
class MarketPriceView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        symbol = request.query_params.get('symbol')

        if not symbol:
            return Response(
                {'error': 'Query parameter "symbol" is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            price = get_current_market_price(symbol.upper())
        except Exception:
            return Response(
                {'error': 'Market data is currently unavailable.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        return Response({
            'symbol': symbol.upper(),
            'price': str(price),
            'currency': 'USD',
        })
