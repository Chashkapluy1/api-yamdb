from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """
    Разрешает доступ только пользователям с ролью 'admin'
    или суперпользователям.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_admin or request.user.is_superuser
        )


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


class IsAuthorModeratorAdminOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        """
        Разрешает GET-запросы всем.
        Разрешает POST-запросы только аутентифицированным пользователям.
        """
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        """
        Разрешает GET-запросы всем.
        Разрешает PATCH/DELETE автору, модератору или админу.
        """
        if request.method in permissions.SAFE_METHODS:
            return True

        if not request.user.is_authenticated:
            return False

        return (
            obj.author == request.user
            or request.user.is_moderator
            or request.user.is_admin
            or request.user.is_superuser
        )
