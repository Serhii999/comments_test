from rest_framework.test import APITestCase

from .models import User

COOKIE = "refresh_token"


class AuthApiTests(APITestCase):
    payload = {"user_name": "Alice", "email": "Alice@Example.com", "password": "Tr1cky-Passw0rd"}

    def register(self):
        return self.client.post("/api/auth/register/", self.payload, format="json")

    def refresh_with(self, token):
        self.client.cookies[COOKIE] = token
        return self.client.post("/api/auth/refresh/", {}, format="json")

    def test_register_login_refresh_me(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["user"]["email"], "alice@example.com")
        self.assertNotIn("password", response.data["user"])

        login = self.client.post(
            "/api/auth/login/", {"user_name": "alice", "password": self.payload["password"]}, format="json"
        )
        self.assertEqual(login.status_code, 200)
        self.assertEqual(login.data["user"]["user_name"], "Alice")

        refreshed = self.client.post("/api/auth/refresh/", {}, format="json")
        self.assertEqual(refreshed.status_code, 200)
        self.assertEqual(refreshed.data["user"]["user_name"], "Alice")

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refreshed.data['access']}")
        self.assertEqual(self.client.get("/api/auth/me/").data["user_name"], "Alice")

    def test_refresh_token_only_in_httponly_cookie(self):
        response = self.register()
        self.assertNotIn("refresh", response.data)
        cookie = response.cookies[COOKIE]
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Strict")
        self.assertEqual(cookie["path"], "/api/auth/")

    def test_refresh_token_is_single_use(self):
        old = self.register().cookies[COOKIE].value
        new = self.refresh_with(old).cookies[COOKIE].value
        self.assertNotEqual(old, new)
        self.assertEqual(self.refresh_with(old).status_code, 401)
        self.assertEqual(self.refresh_with(new).status_code, 200)

    def test_logout_revokes_refresh_token(self):
        token = self.register().cookies[COOKIE].value
        response = self.client.post("/api/auth/logout/", {}, format="json")
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.cookies[COOKIE].value, "")
        self.assertEqual(self.refresh_with(token).status_code, 401)

    def test_refresh_rejected_without_valid_session(self):
        self.assertEqual(self.client.post("/api/auth/refresh/", {}, format="json").status_code, 401)
        self.assertEqual(self.refresh_with("garbage").status_code, 401)
        token = self.register().cookies[COOKIE].value
        User.objects.update(is_active=False)
        self.assertEqual(self.refresh_with(token).status_code, 401)

    def test_cross_site_and_form_requests_rejected(self):
        self.register()
        self.assertEqual(
            self.client.post("/api/auth/refresh/", {}, format="json", HTTP_SEC_FETCH_SITE="cross-site").status_code,
            403,
        )
        self.assertEqual(self.client.post("/api/auth/login/", {"user_name": "Alice"}).status_code, 415)

    def test_wrong_password(self):
        self.register()
        response = self.client.post("/api/auth/login/", {"user_name": "Alice", "password": "wrong"}, format="json")
        self.assertEqual(response.status_code, 401)

    def test_duplicates_and_weak_password(self):
        self.register()
        duplicate = self.client.post("/api/auth/register/", {**self.payload, "user_name": "ALICE"}, format="json")
        self.assertEqual(set(duplicate.data), {"user_name", "email"})

        weak = self.client.post(
            "/api/auth/register/", {"user_name": "Bob", "email": "bob@example.com", "password": "123"}, format="json"
        )
        self.assertIn("password", weak.data)

    def test_me_requires_token(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
