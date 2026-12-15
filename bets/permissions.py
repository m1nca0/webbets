import time

from rest_framework.permissions import SAFE_METHODS, BasePermission

class TotpRequired(BasePermission):
    message = "Вы двойную авторизацию не прошли"

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        totp_timeout = request.session.get("totp_timeout")
        return bool(
            request.user.is_authenticated
            and request.session.get("totp_activated", False)
            and isinstance(totp_timeout, (int, float))
            and totp_timeout > time.time()
        )