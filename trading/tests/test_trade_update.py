
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse

from trading.models import Trade
from portfolios.models import Portfolio
from instruments.models import Instrument


User = get_user_model()


class TradeUpdateTests(APITestCase):

    def setUp(self):
        trader_group, _ = Group.objects.get_or_create(name='Trader')
        readonly_group, _ = Group.objects.get_or_create(name='ReadOnly')
        admin_group, _ = Group.objects.get_or_create(name='Admin')

        self.trader = User.objects.create_user(
            username='trader',
            password='test123'
        )
        self.trader.groups.add(trader_group)

        self.other_trader = User.objects.create_user(
            username='other_trader',
            password='test123'
        )
        self.other_trader.groups.add(trader_group)

        self.readonly = User.objects.create_user(
            username='readonly',
            password='test123'
        )
        self.readonly.groups.add(readonly_group)

        self.admin = User.objects.create_user(
            username='admin',
            password='test123'
        )
        self.admin.groups.add(admin_group)

        self.portfolio = Portfolio.objects.create(
            user=self.trader,
            name='Trader Portfolio',
            initial_balance=10000,
            current_balance=10000,
        )

        self.other_portfolio = Portfolio.objects.create(
            user=self.other_trader,
            name='Other Portfolio',
            initial_balance=10000,
            current_balance=10000,
        )

        self.instrument = Instrument.objects.create(
            symbol='EURUSD',
            name='Euro / US Dollar',
            required_margin=0
        )

        self.trade = self.create_trade(self.portfolio)
        self.other_trade = self.create_trade(self.other_portfolio)

        self.url = reverse(
            'trade-detail',
            kwargs={'pk': self.trade.pk}
        )

    def create_trade(self, portfolio):
        return Trade.objects.create(
            portfolio=portfolio,
            instrument=self.instrument,
            side=Trade.TradeSide.BUY,
            entry_price=Decimal('1.10000'),
            stop_loss=Decimal('1.09000'),
            take_profit=Decimal('1.12000'),
            quantity=Decimal('1000'),
            planned_risk=Decimal('10.00')
        )

    def test_trader_can_patch_own_open_trade(self):
        self.client.force_authenticate(self.trader)

        response = self.client.patch(
            self.url,
            {'entry_price': '1.10500'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.trade.refresh_from_db()
        self.assertEqual(
            self.trade.entry_price,
            Decimal('1.10500')
        )

    def test_trader_can_put_own_open_trade(self):
        self.client.force_authenticate(self.trader)

        response = self.client.put(
            self.url,
            {
                'entry_price': '1.10500',
                'stop_loss': '1.09500',
                'take_profit': '1.12500',
                'quantity': '2000',
                'planned_risk': '20.00',
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.trade.refresh_from_db()
        self.assertEqual(self.trade.quantity, Decimal('2000'))
        self.assertEqual(self.trade.planned_risk, Decimal('20.00'))

    def test_trader_cannot_update_another_users_trade(self):
        self.client.force_authenticate(self.trader)

        response = self.client.patch(
            reverse('trade-detail', kwargs={'pk': self.other_trade.pk}),
            {'entry_price': '1.10500'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_admin_can_update_another_users_trade(self):
        self.client.force_authenticate(self.admin)

        response = self.client.patch(
            reverse('trade-detail', kwargs={'pk': self.other_trade.pk}),
            {'entry_price': '1.10500'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.other_trade.refresh_from_db()
        self.assertEqual(
            self.other_trade.entry_price,
            Decimal('1.10500')
        )

    def test_readonly_cannot_update_trade(self):
        self.client.force_authenticate(self.readonly)

        response = self.client.patch(
            self.url,
            {'entry_price': '1.10500'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_closed_trade_cannot_be_updated(self):
        self.trade.close(Decimal('1.11000'))

        self.client.force_authenticate(self.trader)

        response = self.client.patch(
            self.url,
            {'entry_price': '1.10500'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.trade.refresh_from_db()
        self.assertEqual(
            self.trade.entry_price,
            Decimal('1.10000')
        )

    def test_invalid_stop_loss_is_rejected(self):
        self.client.force_authenticate(self.trader)

        response = self.client.patch(
            self.url,
            {'stop_loss': '1.11000'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.trade.refresh_from_db()
        self.assertEqual(
            self.trade.stop_loss,
            Decimal('1.09000')
        )
