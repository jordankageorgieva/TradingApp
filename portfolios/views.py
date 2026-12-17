
from django.shortcuts import get_object_or_404

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter

from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminOrTraderReadOnly

from portfolios.models import Portfolio
from portfolios.pagination import PortfolioPagination
from portfolios.serializers import (
    PortfolioSummarySerializer,
    PortfolioListSerializer,
    PortfolioSerializer,
    PortfolioPerformanceSerializer,
)
from portfolios.services import (
    get_portfolio_summary,
    get_portfolio_performance,
)

def get_portfolio_queryset(user):
    if user.groups.filter(name='Admin').exists():
        return Portfolio.objects.all()

    return Portfolio.objects.filter(user=user)

class PortfolioSummaryAPIView(APIView):
    permission_classes = [IsAdminOrTraderReadOnly]

    @extend_schema(responses=PortfolioSummarySerializer)
    def get(self, request, portfolio_id):
        portfolio = get_object_or_404(
            get_portfolio_queryset(request.user),
            pk=portfolio_id
        )

        summary = get_portfolio_summary(portfolio)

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
    permission_classes = [IsAdminOrTraderReadOnly]
    pagination_class = PortfolioPagination

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Portfolio.objects.none()

        queryset = get_portfolio_queryset(self.request.user)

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
            queryset = queryset.filter(
                is_active=is_active.lower() == 'true'
            )

        return queryset

class PortfolioDetailView(RetrieveAPIView):
    serializer_class = PortfolioSerializer
    permission_classes = [IsAdminOrTraderReadOnly]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Portfolio.objects.none()

        return get_portfolio_queryset(self.request.user)

class PortfolioPerformanceView(APIView):
    permission_classes = [IsAdminOrTraderReadOnly]

    @extend_schema(responses=PortfolioPerformanceSerializer)
    def get(self, request, pk):
        portfolio = get_object_or_404(
            get_portfolio_queryset(request.user),
            pk=pk
        )

        performance = get_portfolio_performance(portfolio)

        serializer = PortfolioPerformanceSerializer(
            instance=performance
        )

        return Response(serializer.data)