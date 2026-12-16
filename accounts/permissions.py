
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrTraderReadOnly(BasePermission):
    """
    Admin: all HTTP methods.
    Trader: all HTTP methods.
    ReadOnly: safe methods only (GET, HEAD, OPTIONS).
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        groups = user.groups.values_list('name', flat=True)

        if 'Admin' in groups or 'Trader' in groups:
            return True

        if 'ReadOnly' in groups and request.method in SAFE_METHODS:
            return True

        return False


class IsAdminGroup(BasePermission):
    """Only members of the Admin group."""

    def has_permission(self, request, view):
        user = request.user

        return (
            user
            and user.is_authenticated
            and user.groups.filter(name='Admin').exists()
        )
