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