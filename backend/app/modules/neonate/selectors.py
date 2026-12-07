"""Read-only queries. Members only ever see published content."""
from django.db.models import Prefetch, Q

from .models import AgeGroup, CareArticle, VaccinationSchedule, Vaccine


def published_articles(category=None, age_group=None):
    articles = CareArticle.objects.filter(is_published=True)
    if category:
        articles = articles.filter(category=category)
    if age_group:
        # Show articles for this age group plus those meant for all ages
        articles = articles.filter(Q(age_group=age_group) | Q(age_group=AgeGroup.ALL))
    return articles


def published_vaccines():
    live_doses = VaccinationSchedule.objects.filter(is_published=True)
    return Vaccine.objects.filter(is_published=True).prefetch_related(
        Prefetch("schedule_entries", queryset=live_doses)
    )
