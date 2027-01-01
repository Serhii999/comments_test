from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainSerializer

from .models import User
from .validators import HOME_PAGE_MAX_LENGTH, USER_NAME_MAX_LENGTH, validate_user_name, validate_web_url


class UserSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="username", read_only=True)

    class Meta:
        model = User
        fields = ("id", "user_name", "email", "home_page")


class RegisterSerializer(serializers.Serializer):
    user_name = serializers.CharField(max_length=USER_NAME_MAX_LENGTH, validators=[validate_user_name])
    email = serializers.EmailField(max_length=254)
    home_page = serializers.CharField(
        max_length=HOME_PAGE_MAX_LENGTH,
        required=False,
        allow_blank=True,
        default="",
        validators=[validate_web_url],
    )
    password = serializers.CharField(write_only=True, max_length=128, trim_whitespace=False)

    def validate_user_name(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("This user name is already taken.")
        return value

    def validate_email(self, value):
        value = value.lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("This e-mail is already registered.")
        return value

    def validate(self, attrs):
        candidate = User(username=attrs["user_name"], email=attrs["email"])
        try:
            validate_password(attrs["password"], candidate)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": list(error.messages)})
        return attrs


class LoginSerializer(TokenObtainSerializer):
    """Accepts the same `user_name` field that registration uses."""

    username_field = "user_name"

    def validate(self, attrs):
        user_name = attrs.pop(self.username_field)
        existing = User.objects.filter(username__iexact=user_name).values_list("username", flat=True).first()
        attrs[User.USERNAME_FIELD] = existing or user_name
        self.username_field = User.USERNAME_FIELD
        return super().validate(attrs)
