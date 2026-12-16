from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from rest_framework.test import APIRequestFactory


from django.contrib.auth.models import Group
from accounts.permissions import IsAdminOrTraderReadOnly
from django.contrib.auth import get_user_model

User = get_user_model()

class TradeRolePermissionTests(TestCase):

    def setUp(self):
        self.factory = APIRequestFactory()
        self.permission = IsAdminOrTraderReadOnly()

        self.admin_group = Group.objects.create(name='Admin')
        self.trader_group = Group.objects.create(name='Trader')
        self.readonly_group = Group.objects.create(name='ReadOnly')

        self.admin = User.objects.create_user(
            username='admin',
            password='test123'
        )
        self.admin.groups.add(self.admin_group)

        self.trader = User.objects.create_user(
            username='trader_role',
            password='test123'
        )
        self.trader.groups.add(self.trader_group)

        self.readonly = User.objects.create_user(
            username='readonly',
            password='test123'
        )
        self.readonly.groups.add(self.readonly_group)

        self.no_group = User.objects.create_user(
            username='no_group',
            password='test123'
        )

    def check_permission(self, user, method):
        request = getattr(self.factory, method.lower())('/')
        request.user = user
        return self.permission.has_permission(request, None)

    def test_admin_has_full_access(self):
        for method in ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']:
            with self.subTest(method=method):
                self.assertTrue(
                    self.check_permission(self.admin, method)
                )

    def test_trader_has_full_access(self):
        for method in ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']:
            with self.subTest(method=method):
                self.assertTrue(
                    self.check_permission(self.trader, method)
                )

    def test_readonly_can_only_view(self):
        for method in ['GET', 'HEAD', 'OPTIONS']:
            with self.subTest(method=method):
                self.assertTrue(
                    self.check_permission(self.readonly, method)
                )

        for method in ['POST', 'PUT', 'PATCH', 'DELETE']:
            with self.subTest(method=method):
                self.assertFalse(
                    self.check_permission(self.readonly, method)
                )

    def test_user_without_group_has_no_access(self):
        self.assertFalse(
            self.check_permission(self.no_group, 'GET')
        )