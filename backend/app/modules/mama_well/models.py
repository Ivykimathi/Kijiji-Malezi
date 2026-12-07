from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class MoodEntry(models.Model):
    class MoodScore(models.IntegerChoices):
        VERY_LOW = 1, "Very low"
        LOW = 2, "Low"
        NEUTRAL = 3, "Neutral"
        GOOD = 4, "Good"
        VERY_GOOD = 5, "Very good"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mood_entries")
    mood_score = models.PositiveSmallIntegerField(choices=MoodScore.choices)
    note = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.CheckConstraint(condition=Q(mood_score__gte=1, mood_score__lte=5), name="mood_score_between_1_and_5"),
        ]

    def __str__(self):
        return f"Private mood check-in {self.pk} for user {self.owner_id}"


class ExpertProfile(models.Model):
    class VerificationStatus(models.TextChoices):
        UNVERIFIED = "unverified", "Unverified"
        PENDING = "pending", "Pending review"
        VERIFIED = "verified", "Verified"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="expert_profile")
    public_name = models.CharField(max_length=100)
    biography = models.CharField(max_length=1000, blank=True)
    credential_summary = models.CharField(max_length=300, blank=True)
    verification_status = models.CharField(max_length=12, choices=VerificationStatus.choices, default=VerificationStatus.UNVERIFIED)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_expert_profiles",
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(verification_status="verified", verified_at__isnull=False, verified_by__isnull=False)
                    | (~Q(verification_status="verified") & Q(verified_at__isnull=True, verified_by__isnull=True))
                ),
                name="expert_verification_has_audit",
            ),
        ]

    def clean(self):
        if self.verification_status == self.VerificationStatus.VERIFIED:
            if not (self.verified_at and self.verified_by_id):
                raise ValidationError("Verified profiles require a verification timestamp and staff reviewer.")
            if self.verified_by and not self.verified_by.is_staff:
                raise ValidationError({"verified_by": "Only a staff reviewer may verify credentials."})
        elif self.verified_at or self.verified_by_id:
            raise ValidationError("Verification audit fields may only be set for a verified profile.")

    def __str__(self):
        return f"{self.public_name} ({self.get_verification_status_display()})"


class QASession(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"

    expert = models.ForeignKey(ExpertProfile, on_delete=models.PROTECT, related_name="sessions")
    title = models.CharField(max_length=140)
    description = models.CharField(max_length=1000, blank=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.SCHEDULED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("starts_at",)

    def clean(self):
        if self.ends_at and self.starts_at and self.ends_at <= self.starts_at:
            raise ValidationError({"ends_at": "The session must end after it starts."})

    def __str__(self):
        return self.title

    @property
    def accepts_questions(self):
        return self.status == self.Status.SCHEDULED and self.ends_at >= timezone.now()


class ExpertQuestion(models.Model):
    session = models.ForeignKey(QASession, on_delete=models.CASCADE, related_name="questions")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="expert_questions")
    body = models.CharField(
        max_length=1500,
        help_text="Questions are visible to authenticated participants in this session. Do not include identifying or highly sensitive personal details.",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at",)

    def __str__(self):
        return f"Question {self.pk} for session {self.session_id}"


class ExpertAnswer(models.Model):
    question = models.ForeignKey(ExpertQuestion, on_delete=models.CASCADE, related_name="answers")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="expert_answers")
    body = models.CharField(max_length=3000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at",)

    def __str__(self):
        return f"Answer {self.pk} to question {self.question_id}"
