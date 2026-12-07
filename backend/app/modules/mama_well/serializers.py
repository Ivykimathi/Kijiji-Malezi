from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import ExpertAnswer, ExpertProfile, ExpertQuestion, MoodEntry, QASession


class MoodEntrySerializer(serializers.ModelSerializer):
    owner_id = serializers.IntegerField(read_only=True)
    mood_score = serializers.IntegerField(
        min_value=1,
        max_value=5,
        help_text="Self-reported wellbeing check-in only; this is not a clinical screening or diagnosis.",
    )

    class Meta:
        model = MoodEntry
        fields = ("id", "owner_id", "mood_score", "note", "created_at", "updated_at")
        read_only_fields = ("id", "owner_id", "created_at", "updated_at")


class ExpertSummarySerializer(serializers.ModelSerializer):
    credential_summary = serializers.SerializerMethodField()

    class Meta:
        model = ExpertProfile
        fields = ("public_name", "biography", "credential_summary", "verification_status")
        read_only_fields = fields

    @extend_schema_field(serializers.CharField())
    def get_credential_summary(self, profile):
        if profile.verification_status == ExpertProfile.VerificationStatus.VERIFIED:
            return profile.credential_summary
        return ""


class ExpertAnswerSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.display_name", read_only=True)
    author_badge = serializers.SerializerMethodField()
    body = serializers.CharField(
        read_only=True,
        help_text="Educational information only; not a diagnosis or treatment recommendation.",
    )

    class Meta:
        model = ExpertAnswer
        fields = ("id", "author_name", "author_badge", "body", "created_at")
        read_only_fields = fields

    @extend_schema_field(serializers.CharField())
    def get_author_badge(self, answer):
        try:
            profile = answer.author.expert_profile
        except ExpertProfile.DoesNotExist:
            return "Community member"
        if profile.verification_status == ExpertProfile.VerificationStatus.VERIFIED:
            return "Verified expert"
        return "Community member"


class ExpertQuestionSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.display_name", read_only=True)
    answers = ExpertAnswerSerializer(many=True, read_only=True)

    class Meta:
        model = ExpertQuestion
        fields = ("id", "session", "author_name", "body", "answers", "created_at")
        read_only_fields = ("id", "session", "author_name", "answers", "created_at")


class QASessionSerializer(serializers.ModelSerializer):
    expert = ExpertSummarySerializer(read_only=True)

    class Meta:
        model = QASession
        fields = ("id", "title", "description", "starts_at", "ends_at", "status", "expert")
        read_only_fields = fields
