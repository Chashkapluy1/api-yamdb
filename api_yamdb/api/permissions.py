from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Разрешает полные права Админу, и только чтение всем остальным.
    """
    def has_permission(self, request, view):
        # Разрешаем безопасные методы (GET, HEAD, OPTIONS) всем.
        if request.method in permissions.SAFE_METHODS:
            return True
        # Разрешаем остальные методы только если пользователь - админ.
        return request.user.is_authenticated and request.user.is_admin
