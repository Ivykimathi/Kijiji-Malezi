from django.contrib import admin

from .models import ContentReport


@admin.register(ContentReport)
class ContentReportAdmin(admin.ModelAdmin):
    list_display = ("id", "target_type", "target_id", "reason", "status", "created_at")
    list_filter = ("target_type", "reason", "status")
    readonly_fields = ("reporter", "target_type", "target_id", "reason", "details", "created_at")
