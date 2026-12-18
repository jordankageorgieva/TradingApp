# Create your tests here.
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from instruments.models import Instrument
from portfolios.models import Portfolio
from positions.models import Position


User = get_user_model()


class PositionAPITests(APITestCase):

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
            current_balance=10000
        )

        self.other_portfolio = Portfolio.objects.create(
            user=self.other_trader,
            name='Other Portfolio',
            initial_balance=10000,
            current_balance=10000
        )

        self.instrument = Instrument.objects.create(
            symbol='EURUSD',
            name='Euro / US Dollar',
            required_margin=0
        )

        self.position = self.create_position(self.portfolio)
        self.other_position = self.create_position(self.other_portfolio)

        self.list_url = reverse('position-list')
        self.detail_url = reverse(
            'position-detail',
            kwargs={'pk': self.position.pk}
        )

    def create_position(self, portfolio):
        return Position.objects.create(
            portfolio=portfolio,
            instrument=self.instrument,
            side=Position.PositionSide.BUY,
            entry_price=Decimal('1.10000'),
            current_price=Decimal('1.11000'),
            quantity=Decimal('1000'),
            unrealized_pnl=Decimal('10.00')
        )

    def test_anonymous_user_cannot_access_positions(self):
        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_trader_sees_only_own_positions(self):
        self.client.force_authenticate(self.trader)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        returned_ids = [
            item['id'] for item in response.data['results']
        ]

        self.assertIn(self.position.id, returned_ids)
        self.assertNotIn(self.other_position.id, returned_ids)

    def test_trader_can_create_position(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'instrument': self.instrument.id,
            'side': 'BUY',
            'entry_price': '1.10000',
            'current_price': '1.12000',
            'quantity': '1000'
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        position = Position.objects.get(id=response.data['id'])

        self.assertEqual(
            position.unrealized_pnl,
            Decimal('20.00')
        )

    def test_sell_position_calculates_pnl(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'instrument': self.instrument.id,
            'side': 'SELL',
            'entry_price': '1.10000',
            'current_price': '1.09000',
            'quantity': '1000'
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        position = Position.objects.get(id=response.data['id'])

        self.assertEqual(
            position.unrealized_pnl,
            Decimal('10.00')
        )

    def test_position_without_current_price_has_zero_pnl(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'instrument': self.instrument.id,
            'side': 'BUY',
            'entry_price': '1.10000',
            'quantity': '1000'
        }, format='json')

        print(response.status_code)
        print(response.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        position = Position.objects.get(id=response.data['id'])

        self.assertEqual(
            position.unrealized_pnl,
            Decimal('0.00')
        )

    def test_trader_cannot_create_position_in_foreign_portfolio(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.other_portfolio.id,
            'instrument': self.instrument.id,
            'side': 'BUY',
            'entry_price': '1.10000',
            'quantity': '1000'
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_trader_can_update_own_position(self):
        self.client.force_authenticate(self.trader)

        response = self.client.patch(self.detail_url, {
            'current_price': '1.12000'
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.position.refresh_from_db()

        self.assertEqual(
            self.position.unrealized_pnl,
            Decimal('20.00')
        )

    def test_trader_cannot_update_foreign_position(self):
        self.client.force_authenticate(self.trader)

        url = reverse(
            'position-detail',
            kwargs={'pk': self.other_position.pk}
        )

        response = self.client.patch(
            url,
            {'current_price': '1.12000'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_readonly_cannot_create_position(self):
        self.client.force_authenticate(self.readonly)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'instrument': self.instrument.id,
            'side': 'BUY',
            'entry_price': '1.10000',
            'quantity': '1000'
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_update_foreign_position(self):
        self.client.force_authenticate(self.admin)

        url = reverse(
            'position-detail',
            kwargs={'pk': self.other_position.pk}
        )

        response = self.client.patch(
            url,
            {'current_price': '1.12000'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_trader_can_delete_own_position(self):
        self.client.force_authenticate(self.trader)

        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Position.objects.filter(pk=self.position.pk).exists()
        )

    def test_trader_cannot_delete_foreign_position(self):
        self.client.force_authenticate(self.trader)

        url = reverse(
            'position-detail',
            kwargs={'pk': self.other_position.pk}
        )

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(
            Position.objects.filter(pk=self.other_position.pk).exists()
        )