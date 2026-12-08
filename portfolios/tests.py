from django.test import TestCase

# Create your tests here.

from decimal import Decimal

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone

from portfolios.models import Portfolio
from portfolios.services import get_portfolio_summary
from transactions.models import Transaction
from trading.models import Trade
from positions.models import Position
from instruments.models import Instrument

from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse


User = get_user_model()


class PortfolioSummaryTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )

        self.portfolio = Portfolio.objects.create(
            name='Test Portfolio',
            initial_balance=Decimal('10000.00'),
            current_balance=Decimal('10000.00'),
            user=self.user
        )

        self.instrument = Instrument.objects.create(
            symbol='EURUSD',
            name='Euro / US Dollar',
            instrument_type='FOREX',
            required_margin=Decimal('0.0100')
        )

    def test_portfolio_summary(self):

        # Deposits
        Transaction.objects.create(
            portfolio=self.portfolio,
            transaction_type='DEPOSIT',
            amount=Decimal('1000.00'),
            transaction_date=timezone.now()
        )

        # Withdrawals
        Transaction.objects.create(
            portfolio=self.portfolio,
            transaction_type='WITHDRAWAL',
            amount=Decimal('200.00'),
            transaction_date=timezone.now()
        )

        # Closed trade
        Trade.objects.create(
            portfolio=self.portfolio,
            instrument=self.instrument,
            side='BUY',
            entry_price=Decimal('1.08000'),
            exit_price=Decimal('1.08500'),
            quantity=Decimal('1.0000'),
            profit_loss=Decimal('500.00'),
            status='CLOSED'
        )

        # Open trade - should not affect realized P/L
        Trade.objects.create(
            portfolio=self.portfolio,
            instrument=self.instrument,
            side='BUY',
            entry_price=Decimal('1.08000'),
            quantity=Decimal('1.0000'),
            status='OPEN'
        )

        # Open position
        Position.objects.create(
            portfolio=self.portfolio,
            instrument=self.instrument,
            side='BUY',
            entry_price=Decimal('1.08000'),
            current_price=Decimal('1.08500'),
            quantity=Decimal('1.0000'),
            unrealized_pnl=Decimal('150.00')
        )

        summary = get_portfolio_summary(self.portfolio)

        self.assertEqual(summary['initial_balance'], Decimal('10000.00'))
        self.assertEqual(summary['deposits'], Decimal('1000.00'))
        self.assertEqual(summary['withdrawals'], Decimal('200.00'))
        self.assertEqual(summary['realized_pnl'], Decimal('500.00'))
        self.assertEqual(summary['unrealized_pnl'], Decimal('150.00'))
        self.assertEqual(summary['balance'], Decimal('11300.00'))
        self.assertEqual(summary['equity'], Decimal('11450.00'))


class PortfolioAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='testpassword123'
        )

        self.other_user = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='testpassword123'
        )

        self.portfolio = Portfolio.objects.create(
            name='My Portfolio',
            initial_balance=Decimal('10000.00'),
            current_balance=Decimal('10000.00'),
            user=self.user
        )

        self.other_portfolio = Portfolio.objects.create(
            name='Other Portfolio',
            initial_balance=Decimal('5000.00'),
            current_balance=Decimal('5000.00'),
            user=self.other_user
        )

        self.url = reverse('portfolio-list')

    def test_portfolio_list_requires_authentication(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_user_sees_only_own_portfolios(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data['count'], 1)
        self.assertEqual(
            response.data['results'][0]['name'],
            'My Portfolio'
        )

    def test_user_cannot_access_other_portfolio(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'portfolio-detail',
            kwargs={'pk': self.other_portfolio.pk}
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

