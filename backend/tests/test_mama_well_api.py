from datetime import timedelta

from django.core.exceptions import ValidationError as DjangoValidationError
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from modules.accounts.models import User
from modules.mama_well.models import ExpertAnswer, ExpertProfile, ExpertQuestion, MoodEntry, QASession


class MamaWellApiTests(TestCase):
    def setUp(self):
        self.member = User.objects.create_user(email="member@example.com", password="StrongPass!2026", display_name="Member")
        self.other = User.objects.create_user(email="other@example.com", password="StrongPass!2026", display_name="Other")
        self.reviewer = User.objects.create_superuser(email="reviewer@example.com", password="StrongPass!2026", display_name="Reviewer")
        self.client = APIClient()
        self.client.force_authenticate(self.member)

    def create_expert_and_session(self, *, verified=True, status=QASession.Status.SCHEDULED):
        expert_user = User.objects.create_user(
            email=f"expert-{ExpertProfile.objects.count()}@example.com",
            password="StrongPass!2026",
            display_name="Expert account",
        )
        profile_values = {
            "user": expert_user,
            "public_name": "Amina N.",
            "biography": "Maternal health educator.",
            "credential_summary": "Registered midwife" if verified else "Unverified claim that must stay hidden",
        }
        if verified:
            profile_values.update(
                verification_status=ExpertProfile.VerificationStatus.VERIFIED,
                verified_at=timezone.now(),
                verified_by=self.reviewer,
            )
        profile = ExpertProfile.objects.create(**profile_values)
        starts = timezone.now() + timedelta(hours=1)
        session = QASession.objects.create(
            expert=profile,
            title="Newborn feeding questions",
            description="Scheduled text Q&A",
            starts_at=starts,
            ends_at=starts + timedelta(hours=1),
            status=status,
        )
        return expert_user, profile, session

    def test_mood_entry_uses_authenticated_owner_and_is_private(self):
        response = self.client.post(
            "/api/v1/wellbeing/mood-entries/",
            {"mood_score": 2, "note": "A difficult day", "owner_id": self.other.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["owner_id"], self.member.pk)
        self.assertEqual(MoodEntry.objects.get().owner, self.member)

        self.client.force_authenticate(self.other)
        other_list = self.client.get("/api/v1/wellbeing/mood-entries/")
        self.assertEqual(other_list.status_code, 200)
        self.assertEqual(other_list.data["results"], [])
        private_detail = self.client.get(f"/api/v1/wellbeing/mood-entries/{response.data['id']}/")
        self.assertEqual(private_detail.status_code, 404)

    def test_owner_can_view_private_history(self):
        entry = MoodEntry.objects.create(owner=self.member, mood_score=4, note="Feeling supported")
        response = self.client.get(f"/api/v1/wellbeing/mood-entries/{entry.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["mood_score"], 4)

    def test_mood_score_is_limited_to_one_through_five(self):
        response = self.client.post("/api/v1/wellbeing/mood-entries/", {"mood_score": 6}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(MoodEntry.objects.count(), 0)

    def test_mood_entries_require_authentication(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/v1/wellbeing/mood-entries/")
        self.assertEqual(response.status_code, 401)

    def test_only_audited_verified_expert_sessions_are_listed(self):
        _, verified_profile, verified_session = self.create_expert_and_session(verified=True)
        _, unverified_profile, _ = self.create_expert_and_session(verified=False)

        response = self.client.get("/api/v1/wellbeing/sessions/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)
        session_data = response.data["results"][0]
        self.assertEqual(session_data["id"], verified_session.pk)
        self.assertEqual(session_data["expert"]["verification_status"], "verified")
        self.assertEqual(session_data["expert"]["credential_summary"], "Registered midwife")
        self.assertEqual(unverified_profile.verification_status, ExpertProfile.VerificationStatus.UNVERIFIED)
        self.assertEqual(verified_profile.verified_by, self.reviewer)

    def test_unverified_session_cannot_be_questioned_or_answered(self):
        _, _, session = self.create_expert_and_session(verified=False)
        response = self.client.post(
            f"/api/v1/wellbeing/sessions/{session.pk}/questions/",
            {"body": "A question"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(ExpertQuestion.objects.count(), 0)

    def test_member_can_submit_question_but_cannot_choose_author_or_session(self):
        _, _, session = self.create_expert_and_session(verified=True)
        response = self.client.post(
            f"/api/v1/wellbeing/sessions/{session.pk}/questions/",
            {"body": "What should I prepare?", "author": self.other.pk, "session": 9999},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        question = ExpertQuestion.objects.get()
        self.assertEqual(question.author, self.member)
        self.assertEqual(question.session, session)

    def test_only_verified_session_host_can_publish_expert_answer(self):
        expert_user, _, session = self.create_expert_and_session(verified=True)
        question = ExpertQuestion.objects.create(session=session, author=self.member, body="What should I prepare?")
        answer_url = f"/api/v1/wellbeing/questions/{question.pk}/answers/"

        denied = self.client.post(answer_url, {"body": "A community answer"}, format="json")
        self.assertEqual(denied.status_code, 403)
        self.assertEqual(ExpertAnswer.objects.count(), 0)

        self.client.force_authenticate(expert_user)
        allowed = self.client.post(answer_url, {"body": "Discuss your situation with a qualified clinician."}, format="json")
        self.assertEqual(allowed.status_code, 201)
        self.assertEqual(ExpertAnswer.objects.count(), 1)
        self.assertEqual(allowed.data["author_badge"], "Verified expert")

    def test_non_staff_cannot_be_recorded_as_verification_reviewer(self):
        expert_user = User.objects.create_user(email="candidate@example.com", password="StrongPass!2026", display_name="Candidate")
        profile = ExpertProfile(
            user=expert_user,
            public_name="Candidate",
            verification_status=ExpertProfile.VerificationStatus.VERIFIED,
            verified_at=timezone.now(),
            verified_by=self.member,
        )
        with self.assertRaises(DjangoValidationError):
            profile.full_clean()
