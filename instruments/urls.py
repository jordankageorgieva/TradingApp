from django.urls import path

from instruments.views import MarketPriceView

urlpatterns = [
    path('api/market-data/', MarketPriceView.as_view(), name='market-data' ),
]