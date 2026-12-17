
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse

User = get_user_model()


class UserRegistrationTests(APITestCase):

    def setUp(self):
        self.url = reverse('user-register')

    def test_registration_creates_user(self):
        data = {
            'username': 'new_trader',
            'email': 'trader@test.com',
            'password': 'StrongPass123!'
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            User.objects.filter(username='new_trader').exists()
        )

    def test_new_user_automatically_gets_trader_group(self):
        data = {
            'username': 'new_trader',
            'email': 'trader@test.com',
            'password': 'StrongPass123!'
        }

        self.client.post(self.url, data)

        user = User.objects.get(username='new_trader')

        self.assertTrue(
            user.groups.filter(name='Trader').exists()
        )

    def test_registration_does_not_allow_role_assignment(self):
        data = {
            'username': 'new_trader',
            'email': 'trader@test.com',
            'password': 'StrongPass123!',
            'groups': ['Admin']
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(username='new_trader')

        self.assertFalse(
            user.groups.filter(name='Admin').exists()
        )
        self.assertTrue(
            user.groups.filter(name='Trader').exists()
        )
