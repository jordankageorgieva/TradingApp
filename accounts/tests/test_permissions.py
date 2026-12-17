
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse

User = get_user_model()

class UserListPermissionTests(APITestCase):

    def setUp(self):
        self.admin_group = Group.objects.create(name='Admin')
        self.trader_group = Group.objects.create(name='Trader')
        self.readonly_group = Group.objects.create(name='ReadOnly')

        self.admin = User.objects.create_user(
            username='admin',
            password='test123'
        )
        self.admin.groups.add(self.admin_group)

        self.trader = User.objects.create_user(
            username='trader',
            password='test123'
        )
        self.trader.groups.add(self.trader_group)

        self.readonly = User.objects.create_user(
            username='readonly',
            password='test123'
        )
        self.readonly.groups.add(self.readonly_group)

        self.url = reverse('users-list')

    def test_admin_can_list_users(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_trader_cannot_list_users(self):
        self.client.force_authenticate(user=self.trader)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_readonly_cannot_list_users(self):
        self.client.force_authenticate(user=self.readonly)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_anonymous_cannot_list_users(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )