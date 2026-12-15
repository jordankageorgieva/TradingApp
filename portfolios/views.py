from django.shortcuts import render, get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from portfolios.models import Portfolio
from portfolios.pagination import PortfolioPagination
from portfolios.serializers import PortfolioSummarySerializer, PortfolioListSerializer, PortfolioSerializer, \
    PortfolioPerformanceSerializer
from portfolios.services import get_portfolio_summary, get_portfolio_performance


# Create your views here.
class PortfolioSummaryAPIView(APIView):
    permission_classes = [IsAuthenticated]
    #
    # def get(self, request):
    #     data = {
    #         "total_balance": 10000,
    #         "invested_amount": 6500,
    #         "available_cash": 3500,
    #         "total_profit_loss": 450,
    #         "total_profit_loss_percent": 6.92,
    #         "open_positions": 3,
    #     }
    #
    #     serializer = PortfolioSummarySerializer(data)
    @extend_schema(responses=PortfolioSummarySerializer)
    def get(self, request, portfolio_id):
        portfolio = get_object_or_404(
            Portfolio,
            pk=portfolio_id,
            user=request.user
        )

        summary = get_portfolio_summary(portfolio)
        print(summary)

        serializer = PortfolioSummarySerializer(summary)
        return Response(serializer.data)

@extend_schema(
    parameters=[
        OpenApiParameter(
            name='is_active',
            type=OpenApiTypes.BOOL,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Filter portfolios by active status'
        ),
        OpenApiParameter(
            name='ordering',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Order portfolios by name, balance(current_balance) or creation date(created_at)'
        )
    ]
)
class PortfolioListAPIView(ListAPIView):
    serializer_class = PortfolioListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PortfolioPagination

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Portfolio.objects.none()

        queryset = Portfolio.objects.filter(
            user=self.request.user
        )

        ordering = self.request.query_params.get('ordering')

        allowed_ordering = [
            'name',
            '-name',
            'current_balance',
            '-current_balance',
            'created_at',
            '-created_at',
        ]

        if ordering in allowed_ordering:
            queryset = queryset.order_by(ordering)

        is_active = self.request.query_params.get('is_active')

        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        return queryset

class PortfolioDetailView(RetrieveAPIView):
    # queryset = Portfolio.objects.all()
    serializer_class = PortfolioSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False) or not getattr(
                self.request.user, "is_authenticated", False
        ):
            return Portfolio.objects.none()
        return Portfolio.objects.filter(user=self.request.user)

    # lookup_field = 'id'
    # lookup_url_kwarg = 'portfolio_id'

class PortfolioPerformanceView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(responses=PortfolioPerformanceSerializer)
    def get(self, request, pk):
        portfolio = get_object_or_404(
            Portfolio,
            pk=pk,
            user=request.user
        )

        performance = get_portfolio_performance(portfolio)

        serializer = PortfolioPerformanceSerializer(
            instance=performance
        )

        return Response(serializer.data)
