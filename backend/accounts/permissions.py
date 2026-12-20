from rest_framework.permissions import BasePermission

from .models import Role


class IsHomeowner(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == Role.HOMEOWNER


class IsInstaller(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == Role.INSTALLER
