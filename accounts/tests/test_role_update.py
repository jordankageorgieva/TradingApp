
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()

class UserRoleUpdateTests(APITestCase):

    def setUp(self):
        self.admin_group, _ = Group.objects.get_or_create(name='Admin')
        self.trader_group, _ = Group.objects.get_or_create(name='Trader')
        self.readonly_group, _ = Group.objects.get_or_create(name='ReadOnly')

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

        self.url = reverse(
            'user-role-update',
            kwargs={'pk': self.trader.pk}
        )

    def test_admin_can_change_user_role(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            self.url,
            {'role': 'ReadOnly'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.trader.refresh_from_db()

        self.assertTrue(
            self.trader.groups.filter(name='ReadOnly').exists()
        )
        self.assertFalse(
            self.trader.groups.filter(name='Trader').exists()
        )

    def test_admin_can_assign_admin_role(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            self.url,
            {'role': 'Admin'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.trader.refresh_from_db()
        self.assertTrue(
            self.trader.groups.filter(name='Admin').exists()
        )

    def test_trader_cannot_change_user_role(self):
        self.client.force_authenticate(user=self.trader)

        response = self.client.patch(
            self.url,
            {'role': 'ReadOnly'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_readonly_cannot_change_user_role(self):
        self.client.force_authenticate(user=self.readonly)

        response = self.client.patch(
            self.url,
            {'role': 'Trader'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_anonymous_cannot_change_user_role(self):
        response = self.client.patch(
            self.url,
            {'role': 'ReadOnly'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_invalid_role_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            self.url,
            {'role': 'SuperUser'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_last_admin_cannot_be_demoted(self):
        self.client.force_authenticate(user=self.admin)

        admin_url = reverse(
            'user-role-update',
            kwargs={'pk': self.admin.pk}
        )

        response = self.client.patch(
            admin_url,
            {'role': 'Trader'},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.admin.refresh_from_db()
        self.assertTrue(
            self.admin.groups.filter(name='Admin').exists()
        )

    def test_admin_can_demote_an_admin_if_another_admin_exists(self):
        another_admin = User.objects.create_user(
            username='admin2',
            password='test123'
        )
        another_admin.groups.add(self.admin_group)

        self.client.force_authenticate(user=self.admin)

        admin_url = reverse(
            'user-role-update',
            kwargs={'pk': another_admin.pk}
        )

        response = self.client.patch(
            admin_url,
            {'role': 'Trader'},
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        another_admin.refresh_from_db()
        self.assertTrue(
            another_admin.groups.filter(name='Trader').exists()
        )
        self.assertTrue(
            self.admin.groups.filter(name='Admin').exists()
        )