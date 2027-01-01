from rest_framework import serializers

from accounts.validators import HOME_PAGE_MAX_LENGTH, USER_NAME_MAX_LENGTH, validate_user_name, validate_web_url

from .models import Comment
from .services.comments import CommentService
from .services.markup import MarkupError, MarkupValidator

TEXT_MAX_LENGTH = 10000


class CommentQuerySerializer(serializers.Serializer):
    ordering = serializers.ChoiceField(
        choices=CommentService.ordering_choices(),
        default=CommentService.DEFAULT_ORDERING,
    )


class CommentSerializer(serializers.ModelSerializer):
    parent = serializers.PrimaryKeyRelatedField(read_only=True)
    author_id = serializers.IntegerField(source="user_id", read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ("id", "parent", "author_id", "user_name", "email", "home_page", "text", "created_at", "replies")

    def get_replies(self, comment):
        return [self.to_representation(reply) for reply in getattr(comment, "replies", [])]


class CommentCreateSerializer(serializers.Serializer):
    parent = serializers.PrimaryKeyRelatedField(
        queryset=Comment.objects.all(),
        required=False,
        allow_null=True,
        default=None,
    )
    user_name = serializers.CharField(max_length=USER_NAME_MAX_LENGTH, validators=[validate_user_name])
    email = serializers.EmailField(max_length=254)
    home_page = serializers.CharField(
        max_length=HOME_PAGE_MAX_LENGTH,
        required=False,
        allow_blank=True,
        default="",
        validators=[validate_web_url],
    )
    text = serializers.CharField(max_length=TEXT_MAX_LENGTH)

    def get_fields(self):
        fields = super().get_fields()
        if self.context.get("author") is not None:
            # Signed-in users post with their profile data.
            for name in ("user_name", "email", "home_page"):
                fields.pop(name)
        return fields

    def validate_text(self, value):
        try:
            return MarkupValidator().clean(value)
        except MarkupError as error:
            raise serializers.ValidationError(str(error))
