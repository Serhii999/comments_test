from django.db import IntegrityError, transaction
from rest_framework import generics, permissions, serializers, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError

from .serializers import LoginSerializer, RegisterSerializer, UserSerializer
from .services import AccountService, RefreshCookie, TokenService


class AuthView(APIView):
    authentication_classes = ()
    permission_classes = (permissions.AllowAny,)
    # Cross-site HTML forms cannot send JSON, which adds CSRF protection on top of SameSite=Strict.
    parser_classes = (JSONParser,)
    service_class = AccountService
    token_class = TokenService
    cookie_class = RefreshCookie

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if request.headers.get("Sec-Fetch-Site") == "cross-site":
            raise PermissionDenied("Cross-site requests are not allowed.")

    def get_authenticate_header(self, request):
        return 'Bearer realm="api"'

    def session_response(self, request, user, status_code=status.HTTP_200_OK):
        tokens = self.token_class()
        cookie = self.cookie_class()
        tokens.revoke(cookie.read(request))
        access, refresh = tokens.issue(user)
        response = Response({"user": UserSerializer(user).data, "access": access}, status=status_code)
        return cookie.write(response, refresh)


class RegisterView(AuthView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            with transaction.atomic():
                user = self.service_class().register(
                    username=data["user_name"],
                    email=data["email"],
                    password=data["password"],
                    home_page=data["home_page"],
                )
        except IntegrityError:
            raise serializers.ValidationError({"non_field_errors": ["This user name or e-mail is already taken."]})
        return self.session_response(request, user, status.HTTP_201_CREATED)


class LoginView(AuthView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        return self.session_response(request, serializer.user)


class RefreshView(AuthView):
    def post(self, request):
        cookie = self.cookie_class()
        try:
            user, access, refresh = self.token_class().rotate(cookie.read(request))
        except TokenError as error:
            raise InvalidToken(error.args[0])
        return cookie.write(Response({"user": UserSerializer(user).data, "access": access}), refresh)


class LogoutView(AuthView):
    def post(self, request):
        cookie = self.cookie_class()
        self.token_class().revoke(cookie.read(request))
        return cookie.clear(Response(status=status.HTTP_204_NO_CONTENT))


class MeView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        return self.request.user
