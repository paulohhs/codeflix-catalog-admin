from rest_framework.permissions import BasePermission

from src.core._shared.infrastructure.auth.jwt_auth_service import JWTAuthService


class IsAuthenticated(BasePermission):
    def has_permission(self, request, view) -> bool:
        token = request.headers.get("Authorization", "")

        if not JWTAuthService(token).is_authenticated():
            return False

        return True


class IsAdmin(BasePermission):
    def has_permission(self, request, view) -> bool:
        token = request.headers.get("Authorization", "")

        if not JWTAuthService(token).has_role("admin"):
            return False

        return True
