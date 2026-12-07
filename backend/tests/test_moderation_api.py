from django.test import TestCase
from rest_framework.test import APIClient

from modules.accounts.models import User
from modules.circles.models import Circle, Membership, Post
from modules.moderation.models import ContentReport


class ContentReportApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="reporter@example.com", password="StrongPass!2026", display_name="Reporter")
        self.circle = Circle.objects.create(name="New Parents", slug="new-parents")
        Membership.objects.create(user=self.user, circle=self.circle)
        self.post = Post.objects.create(circle=self.circle, author=self.user, post_type="discussion", body="Please review this.")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def test_member_can_submit_a_report(self):
        response = self.client.post(
            "/api/v1/reports/",
            {"target_type": "post", "target_id": self.post.pk, "reason": "unsafe_advice", "details": "Potentially harmful claim."},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        report = ContentReport.objects.get()
        self.assertEqual(report.reporter, self.user)
        self.assertEqual(report.status, ContentReport.Status.PENDING)
        self.assertNotIn("reporter", response.data)
        self.assertNotIn("status", response.data)

    def test_non_member_cannot_probe_or_report_circle_content(self):
        other = User.objects.create_user(email="outsider@example.com", password="StrongPass!2026", display_name="Outsider")
        self.client.force_authenticate(other)
        response = self.client.post(
            "/api/v1/reports/",
            {"target_type": "post", "target_id": self.post.pk, "reason": "spam"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(ContentReport.objects.count(), 0)

    def test_duplicate_report_is_rejected(self):
        payload = {"target_type": "post", "target_id": self.post.pk, "reason": "spam"}
        first = self.client.post("/api/v1/reports/", payload, format="json")
        second = self.client.post("/api/v1/reports/", payload, format="json")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 400)
        self.assertEqual(ContentReport.objects.count(), 1)
