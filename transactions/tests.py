from django.test import TestCase

# Create your tests here.


from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from portfolios.models import Portfolio
from transactions.models import Transaction


User = get_user_model()


class TransactionAPITests(APITestCase):

    def setUp(self):
        trader_group, _ = Group.objects.get_or_create(name='Trader')
        readonly_group, _ = Group.objects.get_or_create(name='ReadOnly')
        admin_group, _ = Group.objects.get_or_create(name='Admin')

        self.trader = User.objects.create_user(
            username='trader', password='test123'
        )
        self.trader.groups.add(trader_group)

        self.other_trader = User.objects.create_user(
            username='other_trader', password='test123'
        )
        self.other_trader.groups.add(trader_group)

        self.readonly = User.objects.create_user(
            username='readonly', password='test123'
        )
        self.readonly.groups.add(readonly_group)

        self.admin = User.objects.create_user(
            username='admin', password='test123'
        )
        self.admin.groups.add(admin_group)

        self.portfolio = Portfolio.objects.create(
            user=self.trader,
            name='Trader Portfolio',
            initial_balance=Decimal('10000.00'),
            current_balance=Decimal('10000.00')
        )

        self.other_portfolio = Portfolio.objects.create(
            user=self.other_trader,
            name='Other Portfolio',
            initial_balance=Decimal('5000.00'),
            current_balance=Decimal('5000.00')
        )

        self.list_url = reverse('transaction-list')

    def create_transaction(self, transaction_type, amount):
        return Transaction.objects.create(
            portfolio=self.portfolio,
            transaction_type=transaction_type,
            amount=Decimal(amount),
            transaction_date='2026-12-18T10:00:00Z'
        )

    def test_anonymous_user_cannot_access_transactions(self):
        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_trader_can_create_deposit(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'transaction_type': 'DEPOSIT',
            'amount': '500.00',
            'description': 'Test deposit'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data
        )

        self.portfolio.refresh_from_db()

        self.assertEqual(
            self.portfolio.current_balance,
            Decimal('10500.00')
        )

        self.assertEqual(Transaction.objects.count(), 1)

    def test_trader_can_create_withdrawal(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'transaction_type': 'WITHDRAWAL',
            'amount': '300.00'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data
        )

        self.portfolio.refresh_from_db()

        self.assertEqual(
            self.portfolio.current_balance,
            Decimal('9700.00')
        )

    def test_withdrawal_cannot_exceed_balance(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'transaction_type': 'WITHDRAWAL',
            'amount': '15000.00'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.portfolio.refresh_from_db()

        self.assertEqual(
            self.portfolio.current_balance,
            Decimal('10000.00')
        )

        self.assertEqual(Transaction.objects.count(), 0)

    def test_negative_amount_is_rejected(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'transaction_type': 'DEPOSIT',
            'amount': '-100.00'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(Transaction.objects.count(), 0)

    def test_zero_amount_is_rejected(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'transaction_type': 'DEPOSIT',
            'amount': '0.00'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_trader_cannot_use_foreign_portfolio(self):
        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.other_portfolio.id,
            'transaction_type': 'DEPOSIT',
            'amount': '100.00'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(Transaction.objects.count(), 0)

    def test_readonly_cannot_create_transaction(self):
        self.client.force_authenticate(self.readonly)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'transaction_type': 'DEPOSIT',
            'amount': '100.00'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_readonly_can_view_own_transactions(self):
        readonly_portfolio = Portfolio.objects.create(
            user=self.readonly,
            name='ReadOnly Portfolio',
            initial_balance=Decimal('10000.00'),
            current_balance=Decimal('10000.00')
        )

        Transaction.objects.create(
            portfolio=readonly_portfolio,
            transaction_type='DEPOSIT',
            amount=Decimal('100.00'),
            transaction_date='2026-12-18T10:00:00Z'
        )

        self.client.force_authenticate(self.readonly)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_trader_sees_only_own_transactions(self):
        self.create_transaction('DEPOSIT', '100.00')

        Transaction.objects.create(
            portfolio=self.other_portfolio,
            transaction_type='DEPOSIT',
            amount=Decimal('200.00'),
            transaction_date='2026-12-18T10:00:00Z'
        )

        self.client.force_authenticate(self.trader)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_admin_can_create_transaction_for_foreign_portfolio(self):
        self.client.force_authenticate(self.admin)

        response = self.client.post(self.list_url, {
            'portfolio': self.other_portfolio.id,
            'transaction_type': 'DEPOSIT',
            'amount': '500.00'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data
        )

        self.other_portfolio.refresh_from_db()

        self.assertEqual(
            self.other_portfolio.current_balance,
            Decimal('5500.00')
        )

    def test_inactive_portfolio_rejects_transaction(self):
        self.portfolio.is_active = False
        self.portfolio.save()

        self.client.force_authenticate(self.trader)

        response = self.client.post(self.list_url, {
            'portfolio': self.portfolio.id,
            'transaction_type': 'DEPOSIT',
            'amount': '100.00'
        }, format='json')

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(Transaction.objects.count(), 0)

