from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from rest_framework.test import APIRequestFactory
from rest_framework import serializers

from trading.serializers import TradeCreateSerializer
from trading.models import Trade
from portfolios.models import Portfolio
from instruments.models import Instrument
from django.contrib.auth import get_user_model

from decimal import Decimal


User = get_user_model()


class TradeCreateSerializerTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='trader',
            password='test123'
        )

        self.portfolio = Portfolio.objects.create(
            user=self.user,
            name='Test Portfolio',
            initial_balance=10000,
            current_balance=10000,
        )

        self.instrument = Instrument.objects.create(
            symbol='EURUSD',
            name='Euro / US Dollar',
            required_margin= 0,
        )

        request = APIRequestFactory().post('/api/trades/')
        request.user = self.user

        self.context = {'request': request}

        self.valid_data = {
            'portfolio': self.portfolio.id,
            'instrument': self.instrument.id,
            'side': 'BUY',
            'entry_price': '1.10000',
            'stop_loss': '1.09000',
            'take_profit': '1.12000',
            'quantity': '1000',
            'planned_risk': '10.00',
        }

    def test_valid_buy_trade(self):
        serializer = TradeCreateSerializer(
            data=self.valid_data,
            context=self.context
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_valid_sell_trade(self):
        data = {
            **self.valid_data,
            'side': 'SELL',
            'stop_loss': '1.11000',
            'take_profit': '1.08000',
        }

        serializer = TradeCreateSerializer(
            data=data,
            context=self.context
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_buy_stop_loss_must_be_below_entry(self):
        data = {**self.valid_data, 'stop_loss': '1.10000'}

        serializer = TradeCreateSerializer(
            data=data,
            context=self.context
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn('stop_loss', serializer.errors)

    def test_sell_take_profit_must_be_below_entry(self):
        data = {
            **self.valid_data,
            'side': 'SELL',
            'stop_loss': '1.11000',
            'take_profit': '1.12000',
        }

        serializer = TradeCreateSerializer(
            data=data,
            context=self.context
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn('take_profit', serializer.errors)

    def test_planned_risk_must_be_positive(self):
        data = {**self.valid_data, 'planned_risk': '0.00'}

        serializer = TradeCreateSerializer(
            data=data,
            context=self.context
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn('planned_risk', serializer.errors)

    def test_portfolio_must_belong_to_user(self):
        other_user = User.objects.create_user(
            username='other',
            password='test123'
        )

        other_portfolio = Portfolio.objects.create(
            user=other_user,
            name='Other Portfolio',
            initial_balance=10000,
            current_balance = 10000
        )

        data = {
            **self.valid_data,
            'portfolio': other_portfolio.id
        }

        serializer = TradeCreateSerializer(
            data=data,
            context=self.context
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn('portfolio', serializer.errors)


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