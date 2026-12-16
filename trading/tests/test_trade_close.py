# Create your tests here.
from django.test import TestCase
from trading.models import Trade
from portfolios.models import Portfolio
from instruments.models import Instrument
from django.contrib.auth import get_user_model

from decimal import Decimal

User = get_user_model()

class TradeCloseTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='closer',
            password='test123'
        )

        self.portfolio = Portfolio.objects.create(
            user=self.user,
            name='Close Test Portfolio',
            initial_balance=10000,
            current_balance=10000,
        )

        self.instrument = Instrument.objects.create(
            symbol='EURUSD',
            name='Euro / US Dollar',
            required_margin=0
        )

    def create_trade(self, side):
        return Trade.objects.create(
            portfolio=self.portfolio,
            instrument=self.instrument,
            side=side,
            entry_price=Decimal('1.10000'),
            quantity=Decimal('1000'),
            planned_risk=Decimal('10.00')
        )

    def test_buy_trade_profit(self):
        trade = self.create_trade(Trade.TradeSide.BUY)

        trade.close(Decimal('1.11000'))

        self.assertEqual(trade.profit_loss, Decimal('10.00'))
        self.assertEqual(trade.status, Trade.TradeStatus.CLOSED)

    def test_buy_trade_loss(self):
        trade = self.create_trade(Trade.TradeSide.BUY)

        trade.close(Decimal('1.09000'))

        self.assertEqual(trade.profit_loss, Decimal('-10.00'))

    def test_sell_trade_profit(self):
        trade = self.create_trade(Trade.TradeSide.SELL)

        trade.close(Decimal('1.09000'))

        self.assertEqual(trade.profit_loss, Decimal('10.00'))

    def test_sell_trade_loss(self):
        trade = self.create_trade(Trade.TradeSide.SELL)

        trade.close(Decimal('1.11000'))

        self.assertEqual(trade.profit_loss, Decimal('-10.00'))

    def test_cannot_close_trade_twice(self):
        trade = self.create_trade(Trade.TradeSide.BUY)

        trade.close(Decimal('1.11000'))

        with self.assertRaises(ValueError):
            trade.close(Decimal('1.12000'))

    def test_exit_price_must_be_positive(self):
        trade = self.create_trade(Trade.TradeSide.BUY)

        with self.assertRaises(ValueError):
            trade.close(Decimal('0'))