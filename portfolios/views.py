from django.shortcuts import render, get_object_or_404
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from portfolios.models import Portfolio
from portfolios.serializers import PortfolioSummarySerializer, PortfolioListSerializer, PortfolioSerializer
from portfolios.services import get_portfolio_summary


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

class PortfolioListAPIView(ListAPIView):
    serializer_class = PortfolioListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Portfolio.objects.filter(
            user=self.request.user
        )

class PortfolioDetailView(RetrieveAPIView):
    queryset = Portfolio.objects.all()
    serializer_class = PortfolioSerializer

    # lookup_field = 'id'
    # lookup_url_kwarg = 'portfolio_id'
