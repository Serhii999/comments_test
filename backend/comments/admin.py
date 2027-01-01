from django.contrib import admin

from .models import Attachment, Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "user_name", "email", "parent", "created_at")
    search_fields = ("user_name", "email", "text")
    raw_id_fields = ("user", "parent", "root")


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ("id", "original_name", "kind", "size", "comment")
    raw_id_fields = ("comment",)
