
from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdminOrTraderReadOnly(BasePermission):
    """
    Admin: full access.
    Trader: full access to own data.
    ReadOnly: read-only access to own data.
    """

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        groups = set(
            user.groups.values_list('name', flat=True)
        )

        if 'Admin' in groups:
            return True

        if 'Trader' in groups:
            return True

        if 'ReadOnly' in groups:
            return request.method in SAFE_METHODS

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