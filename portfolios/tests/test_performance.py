
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from portfolios.models import Portfolio, PortfolioSnapshot

from django.contrib.auth.models import Group

from django.utils import timezone

from django.utils import timezone
from instruments.models import Instrument
from trading.models import Trade
from transactions.models import Transaction


User = get_user_model()


class PortfolioPerformanceTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='performance_trader',
            password='testpass123'
        )
        trader_group, _ = Group.objects.get_or_create(name='Trader')
        self.user.groups.add(trader_group)

        self.client.force_authenticate(user=self.user)

        self.portfolio = Portfolio.objects.create(
            name='Performance Portfolio',
            initial_balance=Decimal('10000.00'),
            current_balance=Decimal('10000.00'),
            currency='USD',
            user=self.user
        )

        self.instrument = Instrument.objects.create(
            symbol='EURUSD',
            name='Euro / US Dollar',
            instrument_type='FOREX',
            required_margin=Decimal('0.0100')
        )

        self.url = reverse(
            'portfolio-performance',
            kwargs={'pk': self.portfolio.pk}
        )

    def test_performance_endpoint_returns_success(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_performance_does_not_expose_another_users_portfolio(self):
        another_user = User.objects.create_user(
            username='another_trader',
            password='testpass123'
        )

        another_portfolio = Portfolio.objects.create(
            name='Another Portfolio',
            initial_balance=Decimal('5000.00'),
            current_balance=Decimal('5000.00'),
            currency='USD',
            user=another_user
        )

        url = reverse(
            'portfolio-performance',
            kwargs={'pk': another_portfolio.pk}
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_performance_without_profit_returns_zero_percent(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            Decimal(response.data['total_return_percent']),
            Decimal('0.00')
        )

    def test_performance_includes_realized_profit(self):
        from trading.models import Trade

        Trade.objects.create(
            portfolio=self.portfolio,
            instrument=self.instrument,
            side='BUY',
            status='CLOSED',
            entry_price=Decimal('1.10000'),
            exit_price=Decimal('1.11000'),
            quantity=Decimal('1000.0000'),
            planned_risk=Decimal('10.00'),
            profit_loss=Decimal('100.00')
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            Decimal(response.data['total_return_percent']),
            Decimal('1.00')
        )

    def test_deposit_is_not_counted_as_profit(self):

        Transaction.objects.create(
            portfolio=self.portfolio,
            transaction_type='DEPOSIT',
            amount=Decimal('2000.00'),
            transaction_date=timezone.now()
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            Decimal(response.data['total_return_percent']),
            Decimal('0.00')
        )

