from django.conf import settings
from django.db import models
from django.db.models import F, Q

from accounts.validators import HOME_PAGE_MAX_LENGTH, USER_NAME_MAX_LENGTH, validate_user_name, validate_web_url

USER_AGENT_MAX_LENGTH = 512


class Comment(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="comments",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )
    # Top-level comment of the thread; NULL for top-level comments themselves.
    root = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="descendants",
    )
    user_name = models.CharField(max_length=USER_NAME_MAX_LENGTH, validators=[validate_user_name])
    email = models.EmailField()
    home_page = models.CharField(max_length=HOME_PAGE_MAX_LENGTH, blank=True, validators=[validate_web_url])
    text = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=USER_AGENT_MAX_LENGTH, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "comments"
        ordering = ("-created_at", "-id")
        indexes = [
            models.Index(fields=["created_at", "id"], condition=Q(parent__isnull=True), name="comments_root_created_idx"),
            models.Index(fields=["user_name", "id"], condition=Q(parent__isnull=True), name="comments_root_name_idx"),
            models.Index(fields=["email", "id"], condition=Q(parent__isnull=True), name="comments_root_email_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(parent__isnull=True, root__isnull=True) | Q(parent__isnull=False, root__isnull=False),
                name="comments_parent_root_consistent",
            ),
            models.CheckConstraint(condition=~Q(parent=F("id")), name="comments_not_own_parent"),
        ]

    def __str__(self):
        return f"#{self.pk} {self.user_name}"


class Attachment(models.Model):
    class Kind(models.TextChoices):
        IMAGE = "image"
        TEXT = "text"

    comment = models.OneToOneField(Comment, on_delete=models.CASCADE, related_name="attachment")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    original_name = models.CharField(max_length=255)
    storage_key = models.CharField(max_length=255, unique=True)
    content_type = models.CharField(max_length=100)
    size = models.PositiveIntegerField()
    width = models.PositiveSmallIntegerField(null=True, blank=True)
    height = models.PositiveSmallIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "attachments"

    def __str__(self):
        return self.original_name
