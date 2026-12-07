from django.test import TestCase
from rest_framework.test import APIClient

from modules.accounts.models import User
from modules.circles.models import Circle, Comment, Membership, Post


class CircleApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.member = User.objects.create_user(email="member@example.com", password="StrongPass!2026", display_name="Member")
        self.other = User.objects.create_user(email="other@example.com", password="StrongPass!2026", display_name="Other")
        self.circle = Circle.objects.create(name="Expecting Together", slug="expecting-together")
        self.client.force_authenticate(self.member)

    def test_circle_list_requires_authentication(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/v1/circles/")
        self.assertEqual(response.status_code, 401)

    def test_authenticated_member_can_discover_circle_and_member_count(self):
        Membership.objects.create(circle=self.circle, user=self.member)
        response = self.client.get("/api/v1/circles/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"][0]["slug"], "expecting-together")
        self.assertEqual(response.data["results"][0]["member_count"], 1)

    def test_join_is_idempotent_and_unique(self):
        url = f"/api/v1/circles/{self.circle.pk}/membership/"
        first = self.client.post(url)
        second = self.client.post(url)
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(Membership.objects.filter(circle=self.circle, user=self.member).count(), 1)

    def test_only_circle_members_can_read_and_post(self):
        posts_url = f"/api/v1/circles/{self.circle.pk}/posts/"
        denied = self.client.post(posts_url, {"post_type": "question", "body": "How do I prepare?"}, format="json")
        self.assertEqual(denied.status_code, 403)

        self.client.post(f"/api/v1/circles/{self.circle.pk}/membership/")
        created = self.client.post(
            posts_url,
            {"post_type": "question", "body": "How do I prepare?", "author": self.other.pk},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data["author_id"], self.member.pk)
        self.assertEqual(created.data["circle"], self.circle.pk)
        self.assertEqual(Post.objects.count(), 1)

    def test_circle_member_can_comment_but_non_member_cannot(self):
        Membership.objects.create(circle=self.circle, user=self.member)
        post = Post.objects.create(circle=self.circle, author=self.member, post_type="discussion", body="A shared experience.")
        comments_url = f"/api/v1/posts/{post.pk}/comments/"

        denied_client = APIClient()
        denied_client.force_authenticate(self.other)
        denied = denied_client.post(comments_url, {"body": "A comment"}, format="json")
        self.assertEqual(denied.status_code, 403)

        Membership.objects.create(circle=self.circle, user=self.other)
        allowed = denied_client.post(comments_url, {"body": "A comment", "author": self.member.pk}, format="json")
        self.assertEqual(allowed.status_code, 201)
        self.assertEqual(allowed.data["author_id"], self.other.pk)
        self.assertEqual(Comment.objects.count(), 1)

    def test_leave_removes_membership(self):
        Membership.objects.create(circle=self.circle, user=self.member)
        response = self.client.delete(f"/api/v1/circles/{self.circle.pk}/membership/")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Membership.objects.filter(circle=self.circle, user=self.member).exists())
