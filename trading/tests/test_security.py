from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status

from trading.models import Trade
from portfolios.models import Portfolio
from instruments.models import Instrument
from django.contrib.auth import get_user_model

from django.contrib.auth.models import Group

from decimal import Decimal

User = get_user_model()

class TradeSecurityTests(APITestCase):

    def setUp(self):
        self.user_a = User.objects.create_user(
            username='trader_a',
            password='test123'
        )
        trader_group, _ = Group.objects.get_or_create(name='Trader')
        self.user_a.groups.add(trader_group)

        self.user_b = User.objects.create_user(
            username='trader_b',
            password='test123'
        )

        self.portfolio_b = Portfolio.objects.create(
            user=self.user_b,
            name='Private Portfolio',
            initial_balance=10000,
            current_balance=10000,
        )

        self.instrument = Instrument.objects.create(
            symbol='EURUSD',
            name='Euro / US Dollar',
            required_margin=0
        )

        self.trade_b = Trade.objects.create(
            portfolio=self.portfolio_b,
            instrument=self.instrument,
            side=Trade.TradeSide.BUY,
            entry_price=Decimal('1.10000'),
            quantity=Decimal('1000'),
            planned_risk=Decimal('10.00')
        )

        self.client.force_authenticate(user=self.user_a)

    def test_user_cannot_view_another_users_trades(self):
        response = self.client.get('/api/trades/')

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )
        self.assertEqual(response.data['count'], 0)

    def test_user_cannot_view_another_users_trade_detail(self):
        response = self.client.get(
            f'/api/trades/{self.trade_b.id}/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_user_cannot_close_another_users_trade(self):
        response = self.client.post(
            f'/api/trades/close/{self.trade_b.id}/',
            {'exit_price': '1.11000'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.trade_b.refresh_from_db()

        self.assertEqual(
            self.trade_b.status,
            Trade.TradeStatus.OPEN
        )