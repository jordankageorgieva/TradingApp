from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from django.core.cache import cache

from instruments.cache import get_market_price, set_market_price

from decimal import Decimal
from unittest.mock import patch

from instruments.market_data import get_current_market_price


class MarketPriceCacheTests(TestCase):

    def setUp(self):
        cache.clear()

    def test_set_and_get_market_price(self):
        set_market_price('EURUSD', 1.1650)

        price = get_market_price('EURUSD')

        self.assertEqual(price, 1.1650)

    def test_market_price_returns_none_when_missing(self):
        price = get_market_price('GBPUSD')

        self.assertIsNone(price)

    @patch('instruments.market_data.fetch_market_price')
    def test_uses_cached_price_without_api_call(self, mock_fetch):
        set_market_price('EUR/USD', Decimal('1.10000'))

        price = get_current_market_price('EUR/USD')

        self.assertEqual(price, Decimal('1.10000'))
        mock_fetch.assert_not_called()

    @patch('instruments.market_data.fetch_market_price')
    def test_fetches_and_caches_market_price(self, mock_fetch):
        mock_fetch.return_value = Decimal('1.08524')

        price = get_current_market_price('EUR/USD')

        self.assertEqual(price, Decimal('1.08524'))
        mock_fetch.assert_called_once_with('EUR/USD')
        self.assertEqual(
            get_market_price('EUR/USD'),
            Decimal('1.08524')
        )
