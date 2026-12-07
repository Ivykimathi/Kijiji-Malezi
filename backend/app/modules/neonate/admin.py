"""Staff manage content here. Publishing goes through the publishing service."""
from django.contrib import admin, messages

from .exceptions import ContentNotReadyToPublish
from .models import CareArticle, VaccinationSchedule, Vaccine
from .services import publishing


@admin.action(description="Publish selected (needs source and review)")
def publish_selected(modeladmin, request, queryset):
    for item in queryset:
        try:
            publishing.publish(item)
        except ContentNotReadyToPublish as error:
            modeladmin.message_user(request, f"{item}: {error.detail}", messages.ERROR)


@admin.action(description="Unpublish selected")
def unpublish_selected(modeladmin, request, queryset):
    for item in queryset:
        publishing.unpublish(item)


class ReviewedContentAdmin(admin.ModelAdmin):
    readonly_fields = ["is_published"]  # only changed through the actions above
    actions = [publish_selected, unpublish_selected]


@admin.register(CareArticle)
class CareArticleAdmin(ReviewedContentAdmin):
    list_display = ["title", "category", "age_group", "reviewed_on", "is_published"]
    list_filter = ["category", "age_group", "is_published"]
    search_fields = ["title"]


@admin.register(Vaccine)
class VaccineAdmin(ReviewedContentAdmin):
    list_display = ["name", "reviewed_on", "is_published"]


@admin.register(VaccinationSchedule)
class VaccinationScheduleAdmin(ReviewedContentAdmin):
    list_display = ["vaccine", "age_label", "reviewed_on", "is_published"]
    list_filter = ["vaccine", "is_published"]
