from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower

from .validators import HOME_PAGE_MAX_LENGTH, USER_NAME_MAX_LENGTH, validate_user_name, validate_web_url


class User(AbstractUser):
    username = models.CharField(
        max_length=USER_NAME_MAX_LENGTH,
        unique=True,
        validators=[validate_user_name],
    )
    email = models.EmailField(unique=True)
    home_page = models.CharField(max_length=HOME_PAGE_MAX_LENGTH, blank=True, validators=[validate_web_url])

    REQUIRED_FIELDS = ["email"]

    class Meta:
        db_table = "users"
        constraints = [
            models.UniqueConstraint(Lower("username"), name="users_username_ci_uniq"),
            models.UniqueConstraint(Lower("email"), name="users_email_ci_uniq"),
        ]

    def save(self, *args, **kwargs):
        self.email = self.email.lower()
        super().save(*args, **kwargs)
