from rest_framework import permissions


class IsAuthorOrAdminOrReadOnly(permissions.BasePermission):
    """Автор или админ — на изменение, остальные — только чтение."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        return (
            user.is_authenticated
            and (user.is_superuser or getattr(user, 'role', '') == 'admin')
        ) or obj.author == user
