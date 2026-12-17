# Create your tests here.
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group

from portfolios.models import Portfolio

from rest_framework.test import APITestCase
from rest_framework import status


User = get_user_model()


class PortfolioSecurityTests(APITestCase):

    def setUp(self):
        trader_group, _ = Group.objects.get_or_create(name='Trader')

        self.user_a = User.objects.create_user(
            username='user_a',
            password='test123'
        )
        self.user_a.groups.add(trader_group)

        self.user_b = User.objects.create_user(
            username='user_b',
            password='test123'
        )
        self.user_b.groups.add(trader_group)

        self.portfolio_b = Portfolio.objects.create(
            user=self.user_b,
            name='Private Portfolio',
            initial_balance=10000,
            current_balance=10000,
        )

        self.client.force_authenticate(user=self.user_a)

    def test_user_cannot_view_another_users_portfolio(self):
        response = self.client.get(
            f'/api/portfolios/{self.portfolio_b.id}/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_user_cannot_view_another_users_portfolio_summary(self):
        response = self.client.get(
            f'/api/portfolios/{self.portfolio_b.id}/summary/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

