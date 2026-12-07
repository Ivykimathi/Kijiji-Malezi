from django.test import TestCase
from rest_framework.test import APIClient

from modules.accounts.models import MemberProfile, User


class AccountApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_registration_hashes_password_and_creates_profile(self):
        response = self.client.post(
            "/api/v1/auth/register/",
            {"email": "Parent@Example.com", "display_name": "A Parent", "password": "StrongPass!2026"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(email="parent@example.com")
        self.assertTrue(user.check_password("StrongPass!2026"))
        self.assertNotEqual(user.password, "StrongPass!2026")
        self.assertTrue(MemberProfile.objects.filter(user=user).exists())

    def test_login_and_current_user_endpoint(self):
        User.objects.create_user(email="parent@example.com", password="StrongPass!2026", display_name="A Parent")
        token_response = self.client.post(
            "/api/v1/auth/token/",
            {"email": "parent@example.com", "password": "StrongPass!2026"},
            format="json",
        )
        self.assertEqual(token_response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}")
        current_response = self.client.get("/api/v1/me/")
        self.assertEqual(current_response.status_code, 200)
        self.assertEqual(current_response.data["email"], "parent@example.com")
        self.assertNotIn("password", current_response.data)

    def test_current_user_requires_authentication(self):
        response = self.client.get("/api/v1/me/")
        self.assertEqual(response.status_code, 401)
