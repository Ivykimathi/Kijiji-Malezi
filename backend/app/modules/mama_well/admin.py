from django.contrib import admin

from .models import ExpertAnswer, ExpertProfile, ExpertQuestion, QASession


@admin.register(ExpertProfile)
class ExpertProfileAdmin(admin.ModelAdmin):
    list_display = ("public_name", "verification_status", "verified_at", "verified_by")
    list_filter = ("verification_status",)
    search_fields = ("public_name", "user__email", "credential_summary")
    fieldsets = (
        ("Public profile", {"fields": ("user", "public_name", "biography", "credential_summary")}),
        ("Credential review", {"fields": ("verification_status", "verified_at", "verified_by")}),
    )


@admin.register(QASession)
class QASessionAdmin(admin.ModelAdmin):
    list_display = ("title", "expert", "starts_at", "ends_at", "status")
    list_filter = ("status",)
    search_fields = ("title", "expert__public_name")


@admin.register(ExpertQuestion)
class ExpertQuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "session", "author", "created_at")
    readonly_fields = ("session", "author", "body", "created_at")


@admin.register(ExpertAnswer)
class ExpertAnswerAdmin(admin.ModelAdmin):
    list_display = ("id", "question", "author", "created_at")
    readonly_fields = ("question", "author", "body", "created_at")
