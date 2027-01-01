import ipaddress
from dataclasses import dataclass

from django.conf import settings

from comments.models import USER_AGENT_MAX_LENGTH, Comment


@dataclass(frozen=True)
class ClientInfo:
    ip_address: str | None = None
    user_agent: str = ""

    @classmethod
    def from_request(cls, request):
        meta = request.META
        candidates = [meta.get("REMOTE_ADDR")]
        if settings.TRUST_PROXY_HEADERS:
            candidates.insert(0, meta.get("HTTP_X_REAL_IP"))
        return cls(
            ip_address=next((ip for ip in map(cls._parse_ip, candidates) if ip), None),
            user_agent=meta.get("HTTP_USER_AGENT", "")[:USER_AGENT_MAX_LENGTH],
        )

    @staticmethod
    def _parse_ip(value):
        try:
            return str(ipaddress.ip_address(value))
        except ValueError:
            return None


class CommentService:
    SORT_FIELDS = ("user_name", "email", "created_at")
    DEFAULT_ORDERING = "-created_at"

    @classmethod
    def ordering_choices(cls):
        return [choice for field in cls.SORT_FIELDS for choice in (field, f"-{field}")]

    def list_roots(self, ordering=DEFAULT_ORDERING):
        if ordering not in self.ordering_choices():
            raise ValueError(f"Unsupported ordering: {ordering}")
        tie_breaker = "-id" if ordering.startswith("-") else "id"
        return Comment.objects.filter(parent__isnull=True).order_by(ordering, tie_breaker)

    def attach_replies(self, roots):
        """Loads all replies for the given top-level comments in one query and builds the tree."""
        nodes = {}
        for root in roots:
            root.replies = []
            nodes[root.pk] = root
        if not nodes:
            return roots

        descendants = list(Comment.objects.filter(root_id__in=list(nodes)).order_by("created_at", "id"))
        for comment in descendants:
            comment.replies = []
            nodes[comment.pk] = comment
        for comment in descendants:
            nodes[comment.parent_id].replies.append(comment)
        return roots

    def create(self, *, text, client, author=None, parent=None, user_name="", email="", home_page=""):
        if author is not None:
            user_name, email, home_page = author.username, author.email, author.home_page
        comment = Comment.objects.create(
            user=author,
            parent=parent,
            root_id=(parent.root_id or parent.pk) if parent else None,
            user_name=user_name,
            email=email,
            home_page=home_page,
            text=text,
            ip_address=client.ip_address,
            user_agent=client.user_agent,
        )
        comment.replies = []
        return comment
