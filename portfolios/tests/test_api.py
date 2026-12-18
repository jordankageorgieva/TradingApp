# Create your tests here.

from decimal import Decimal
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from portfolios.models import Portfolio
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse

from portfolios.models import Portfolio, PortfolioSnapshot


User = get_user_model()

class PortfolioAPITest(APITestCase):

    def setUp(self):
        trader_group, _ = Group.objects.get_or_create(name='Trader')

        self.user = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='testpassword123'
        )
        self.user.groups.add(trader_group)

        self.other_user = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='testpassword123'
        )
        self.other_user.groups.add(trader_group)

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

    def test_trader_can_create_portfolio(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.url,
            {
                'name': 'New Portfolio',
                'initial_balance': '2500.00',
                'currency': 'EUR',
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        portfolio = Portfolio.objects.get(name='New Portfolio')

        self.assertEqual(portfolio.user, self.user)
        self.assertEqual(portfolio.initial_balance, Decimal('2500.00'))
        self.assertEqual(portfolio.current_balance, Decimal('2500.00'))

    def test_trader_cannot_create_portfolio_with_negative_balance(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.url,
            {
                'name': 'Invalid Portfolio',
                'initial_balance': '-100.00',
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_trader_can_update_own_portfolio(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'portfolio-detail',
            kwargs={'pk': self.portfolio.pk}
        )

        response = self.client.patch(
            url,
            {'name': 'Updated Portfolio'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.portfolio.refresh_from_db()

        self.assertEqual(self.portfolio.name, 'Updated Portfolio')

    def test_trader_cannot_update_other_portfolio(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'portfolio-detail',
            kwargs={'pk': self.other_portfolio.pk}
        )

        response = self.client.patch(
            url,
            {'name': 'Hacked Portfolio'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_trader_can_deactivate_own_portfolio(self):
        self.client.force_authenticate(user=self.user)

        snapshot = PortfolioSnapshot.objects.create(
            portfolio=self.portfolio,
            snapshot_date='2026-12-18',
            initial_balance=Decimal('10000.00'),
            deposits=Decimal('0.00'),
            withdrawals=Decimal('0.00'),
            realized_pnl=Decimal('100.00'),
            unrealized_pnl=Decimal('50.00'),
            balance=Decimal('10100.00'),
            equity=Decimal('10150.00'),
        )

        url = reverse(
            'portfolio-detail',
            kwargs={'pk': self.portfolio.pk}
        )

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        self.portfolio.refresh_from_db()

        self.assertFalse(self.portfolio.is_active)
        self.assertTrue(
            PortfolioSnapshot.objects.filter(pk=snapshot.pk).exists()
        )

    def test_trader_cannot_deactivate_other_portfolio(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'portfolio-detail',
            kwargs={'pk': self.other_portfolio.pk}
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

        self.other_portfolio.refresh_from_db()

        self.assertTrue(self.other_portfolio.is_active)

    def test_readonly_cannot_create_portfolio(self):
        readonly_group, _ = Group.objects.get_or_create(name='ReadOnly')

        readonly_user = User.objects.create_user(
            username='readonly',
            password='testpassword123'
        )
        readonly_user.groups.add(readonly_group)

        self.client.force_authenticate(user=readonly_user)

        response = self.client.post(
            self.url,
            {
                'name': 'ReadOnly Portfolio',
                'initial_balance': '1000.00',
            },
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_trader_can_replace_own_portfolio(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'portfolio-detail',
            kwargs={'pk': self.portfolio.pk}
        )

        response = self.client.put(
            url,
            {
                'name': 'Replaced Portfolio',
                'currency': 'EUR',
                'is_active': True,
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.portfolio.refresh_from_db()

        self.assertEqual(self.portfolio.name, 'Replaced Portfolio')
        self.assertEqual(self.portfolio.currency, 'EUR')

    def test_admin_can_update_other_portfolio(self):
        admin_group, _ = Group.objects.get_or_create(name='Admin')

        admin = User.objects.create_user(
            username='admin',
            password='testpassword123'
        )
        admin.groups.add(admin_group)

        self.client.force_authenticate(user=admin)

        url = reverse(
            'portfolio-detail',
            kwargs={'pk': self.other_portfolio.pk}
        )

        response = self.client.patch(
            url,
            {'name': 'Admin Updated Portfolio'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.other_portfolio.refresh_from_db()

        self.assertEqual(
            self.other_portfolio.name,
            'Admin Updated Portfolio'
        )

    def test_admin_can_deactivate_other_portfolio(self):
        admin_group, _ = Group.objects.get_or_create(name='Admin')

        admin = User.objects.create_user(
            username='admin',
            password='testpassword123'
        )
        admin.groups.add(admin_group)

        self.client.force_authenticate(user=admin)

        url = reverse(
            'portfolio-detail',
            kwargs={'pk': self.other_portfolio.pk}
        )

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        self.other_portfolio.refresh_from_db()

        self.assertFalse(self.other_portfolio.is_active)

    def test_trader_cannot_modify_portfolio_balances(self):
        self.client.force_authenticate(user=self.user)

        url = reverse(
            'portfolio-detail',
            kwargs={'pk': self.portfolio.pk}
        )

        response = self.client.patch(
            url,
            {
                'initial_balance': '50000.00',
                'current_balance': '60000.00',
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.portfolio.refresh_from_db()

        self.assertEqual(
            self.portfolio.initial_balance,
            Decimal('10000.00')
        )
        self.assertEqual(
            self.portfolio.current_balance,
            Decimal('10000.00')
        )
