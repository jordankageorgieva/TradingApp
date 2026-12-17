# Create your tests here.

from decimal import Decimal
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from portfolios.models import Portfolio
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse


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
