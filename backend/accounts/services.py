from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import RefreshToken


class AccountService:
    def register(self, *, username, email, password, home_page=""):
        return get_user_model().objects.create_user(
            username=username,
            email=email,
            password=password,
            home_page=home_page,
        )


class TokenService:
    """Issues, rotates and revokes JWTs. The refresh token lives only in an HttpOnly cookie."""

    def issue(self, user):
        refresh = RefreshToken.for_user(user)
        return str(refresh.access_token), str(refresh)

    def rotate(self, raw_refresh):
        """Returns (user, access, refresh) and revokes the used refresh token."""
        if not raw_refresh:
            raise TokenError("Refresh token is missing.")
        refresh = RefreshToken(raw_refresh)
        user = get_user_model().objects.filter(pk=refresh.get(api_settings.USER_ID_CLAIM)).first()
        if user is None or not api_settings.USER_AUTHENTICATION_RULE(user):
            raise TokenError("No active account found for the given token.")
        _, created = refresh.blacklist()
        if not created:
            raise TokenError("Token is blacklisted.")
        return (user, *self.issue(user))

    def revoke(self, raw_refresh):
        if not raw_refresh:
            return
        try:
            RefreshToken(raw_refresh).blacklist()
        except TokenError:
            pass


class RefreshCookie:
    name = settings.JWT_REFRESH_COOKIE_NAME

    def read(self, request):
        return request.COOKIES.get(self.name)

    def write(self, response, token):
        response.set_cookie(
            self.name,
            token,
            max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()),
            path=settings.JWT_REFRESH_COOKIE_PATH,
            secure=settings.JWT_REFRESH_COOKIE_SECURE,
            httponly=True,
            samesite="Strict",
        )
        return response

    def clear(self, response):
        response.delete_cookie(self.name, path=settings.JWT_REFRESH_COOKIE_PATH, samesite="Strict")
        return response
