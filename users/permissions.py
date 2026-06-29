from rest_framework.permissions import BasePermission
from .models import UserRole

def has_role(user, role):
    return user.is_authenticated and user.roles.filter(role=role).exists()

class IsActiveRole(BasePermission):
    """Check active role from request header: X-Active-Role"""
    required_role = None

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        active_role = request.headers.get('X-Active-Role', '').upper()
        if not active_role:
            return False
        return (
            active_role == self.required_role and
            request.user.roles.filter(role=active_role).exists()
        )

class IsSeller(IsActiveRole):
    required_role = 'SELLER'

class IsBuyer(IsActiveRole):
    required_role = 'BUYER'

class IsDriver(IsActiveRole):
    required_role = 'DRIVER'

class IsAdmin(IsActiveRole):
    required_role = 'ADMIN'
