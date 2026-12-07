"""Data only: tables and choices. No business rules here."""
from django.db import models


class ArticleCategory(models.TextChoices):
    GENERAL_CARE = "general_care", "General newborn care"
    FEEDING = "feeding", "Nutrition and feeding"
    DANGER_SIGNS = "danger_signs", "Danger signs"


class AgeGroup(models.TextChoices):
    ALL = "all", "All ages"
    BIRTH = "birth", "At birth"
    FIRST_MONTH = "first_month", "First month"
    ONE_TO_SIX_MONTHS = "one_to_six_months", "1 to 6 months"
    SIX_TO_TWELVE_MONTHS = "six_to_twelve_months", "6 to 12 months"


class ReviewedContent(models.Model):
    """Shared fields: every piece of health content needs a source and a review."""

    source_name = models.CharField(max_length=200, blank=True)
    source_url = models.URLField(blank=True)
    reviewed_by = models.CharField(max_length=200, blank=True)
    reviewed_on = models.DateField(null=True, blank=True)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class CareArticle(ReviewedContent):
    title = models.CharField(max_length=200)
    summary = models.CharField(max_length=300, blank=True)
    body = models.TextField()
    category = models.CharField(max_length=20, choices=ArticleCategory.choices)
    age_group = models.CharField(max_length=25, choices=AgeGroup.choices, default=AgeGroup.ALL)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title


class Vaccine(ReviewedContent):
    name = models.CharField(max_length=100, unique=True)
    protects_against = models.CharField(max_length=300, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class VaccinationSchedule(ReviewedContent):
    """One recommended dose. Enter values exactly as the Kenyan health guidance states."""

    vaccine = models.ForeignKey(Vaccine, on_delete=models.CASCADE, related_name="schedule_entries")
    age_label = models.CharField(max_length=100)  # text shown to members
    age_in_weeks = models.PositiveIntegerField()  # used only for ordering
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["age_in_weeks"]

    def __str__(self):
        return f"{self.vaccine.name} - {self.age_label}"
