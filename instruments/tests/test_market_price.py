
from decimal import Decimal
from unittest.mock import patch

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

class MarketPriceTests(APITestCase):

    def setUp(self):
        self.url = reverse('market-data')

    def test_market_price_requires_symbol(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    @patch('instruments.views.get_current_market_price')
    def test_market_price_returns_price(self, mock_price):
        mock_price.return_value = Decimal('1.16500')

        response = self.client.get(
            self.url,
            {'symbol': 'eur/usd'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['symbol'], 'EUR/USD')
        self.assertEqual(response.data['price'], '1.16500')
        self.assertEqual(response.data['currency'], 'USD')

    @patch('instruments.views.get_current_market_price')
    def test_market_price_returns_503_when_provider_fails(self, mock_price):
        mock_price.side_effect = Exception('Provider unavailable')

        response = self.client.get(
            self.url,
            {'symbol': 'EUR/USD'}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE
        )

    @patch('instruments.views.get_current_market_price')
    def test_market_price_is_public(self, mock_price):
        mock_price.return_value = Decimal('1.16500')

        response = self.client.get(
            self.url,
            {'symbol': 'EUR/USD'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)