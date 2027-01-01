from django.test import SimpleTestCase
from rest_framework.test import APITestCase

from accounts.models import User

from .models import Comment
from .services.markup import MarkupError, MarkupValidator

URL = "/api/comments/"


class MarkupValidatorTests(SimpleTestCase):
    def setUp(self):
        self.validator = MarkupValidator()

    def test_allowed_markup(self):
        source = '<a href="https://example.com" title="T"><strong>x</strong></a> <i>y</i> <code>z</code>'
        self.assertEqual(self.validator.clean(source), source)

    def test_plain_text_is_escaped(self):
        self.assertEqual(self.validator.clean("a < b & c &amp; d"), "a &lt; b &amp; c &amp; d")
        self.assertEqual(self.validator.clean("&lt;script&gt;"), "&lt;script&gt;")

    def test_rejected_markup(self):
        cases = [
            "<script>alert(1)</script>",
            "<img src=x onerror=alert(1)>",
            "<i>open",
            "close</i>",
            "<i><strong>x</i></strong>",
            '<i onclick="x">y</i>',
            '<a href="javascript:alert(1)">y</a>',
            '<a href="&#106;avascript:alert(1)">y</a>',
            '<a href="data:text/html,x">y</a>',
            "<a href=https://example.com>y</a>",
            '<a href="https://a.com"><a href="https://b.com">y</a></a>',
            "<!-- comment -->",
            "<i/>x",
            "<i> </i>",
        ]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(MarkupError):
                self.validator.clean(case)


class CommentApiTests(APITestCase):
    payload = {"user_name": "Guest1", "email": "guest@example.com", "text": "Hello"}

    def make(self, name, email=None, parent=None):
        return Comment.objects.create(
            user_name=name,
            email=email or f"{name}@example.com",
            text="text",
            parent=parent,
            root_id=(parent.root_id or parent.pk) if parent else None,
        )

    def names(self, query=""):
        return [item["user_name"] for item in self.client.get(URL + query).data["results"]]

    def test_guest_can_create_and_client_info_is_stored(self):
        response = self.client.post(URL, self.payload, format="json", HTTP_USER_AGENT="UA", HTTP_X_REAL_IP="203.0.113.5")
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("ip_address", response.data)
        comment = Comment.objects.get()
        self.assertIsNone(comment.user)
        self.assertEqual(comment.ip_address, "203.0.113.5")
        self.assertEqual(comment.user_agent, "UA")

    def test_validation(self):
        response = self.client.post(
            URL,
            {"user_name": "bad_name", "email": "nope", "home_page": "ftp://example.com", "text": "<b>x</b>"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(set(response.data), {"user_name", "email", "home_page", "text"})

    def test_authenticated_user_posts_with_profile(self):
        user = User.objects.create_user("Alice", "alice@example.com", "S3cure-pass!", home_page="https://alice.dev")
        self.client.force_authenticate(user)
        response = self.client.post(URL, {"text": "Hi", "user_name": "Mallory"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["user_name"], "Alice")
        self.assertEqual(response.data["author_id"], user.pk)
        self.assertEqual(response.data["home_page"], "https://alice.dev")

    def test_reply_tree(self):
        root = self.make("root")
        reply = self.client.post(URL, {**self.payload, "parent": root.pk}, format="json").data
        nested = self.client.post(URL, {**self.payload, "parent": reply["id"]}, format="json").data
        self.assertEqual(Comment.objects.get(pk=nested["id"]).root_id, root.pk)

        with self.assertNumQueries(3):
            data = self.client.get(URL).data
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["results"][0]["replies"][0]["replies"][0]["id"], nested["id"])

    def test_ordering(self):
        self.make("bob", "a@example.com")
        self.make("alice", "c@example.com")
        self.make("carl", "b@example.com")
        self.assertEqual(self.names(), ["carl", "alice", "bob"])
        self.assertEqual(self.names("?ordering=created_at"), ["bob", "alice", "carl"])
        self.assertEqual(self.names("?ordering=user_name"), ["alice", "bob", "carl"])
        self.assertEqual(self.names("?ordering=-user_name"), ["carl", "bob", "alice"])
        self.assertEqual(self.names("?ordering=email"), ["bob", "carl", "alice"])
        self.assertEqual(self.names("?ordering=-email"), ["alice", "carl", "bob"])
        self.assertEqual(self.client.get(URL + "?ordering=ip_address").status_code, 400)

    def test_pagination(self):
        Comment.objects.bulk_create(Comment(user_name=f"u{i}", email="u@example.com", text="t") for i in range(26))
        self.assertEqual(len(self.client.get(URL).data["results"]), 25)
        self.assertEqual(len(self.client.get(URL + "?page=2").data["results"]), 1)
