"""Shape and validate data going in and out. No business rules."""
from rest_framework import serializers

from .constants import DANGER_SIGN_NOTICE
from .models import AgeGroup, ArticleCategory, CareArticle, VaccinationSchedule, Vaccine

SOURCE_FIELDS = ["source_name", "source_url", "reviewed_by", "reviewed_on"]


class ArticleFilterSerializer(serializers.Serializer):
    """Validates ?category= and ?age_group= on the articles list."""

    category = serializers.ChoiceField(choices=ArticleCategory.choices, required=False)
    age_group = serializers.ChoiceField(choices=AgeGroup.choices, required=False)


class CareArticleSerializer(serializers.ModelSerializer):
    medical_attention_notice = serializers.SerializerMethodField()

    class Meta:
        model = CareArticle
        fields = ["id", "title", "summary", "body", "category", "age_group",
                  "medical_attention_notice", *SOURCE_FIELDS]

    def get_medical_attention_notice(self, article):
        if article.category == ArticleCategory.DANGER_SIGNS:
            return DANGER_SIGN_NOTICE
        return None


class VaccinationScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = VaccinationSchedule
        fields = ["id", "age_label", "notes", *SOURCE_FIELDS]


class VaccineSerializer(serializers.ModelSerializer):
    schedule = VaccinationScheduleSerializer(source="schedule_entries", many=True, read_only=True)

    class Meta:
        model = Vaccine
        fields = ["id", "name", "protects_against", "description", "schedule", *SOURCE_FIELDS]
