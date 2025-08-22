from rest_framework import permissions


class IsAuthorModeratorAdminOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Проверяем, что пользователь аутентифицирован перед проверкой роли
        if not request.user.is_authenticated:
            return request.method in permissions.SAFE_METHODS

        return (
            request.method in permissions.SAFE_METHODS
            or obj.author == request.user
            or request.user.role in ['moderator', 'admin']
            or request.user.is_superuser
        )
