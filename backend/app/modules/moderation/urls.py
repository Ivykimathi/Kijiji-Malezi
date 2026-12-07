from django.urls import path

from .views import ContentReportCreateView

urlpatterns = [
    path("reports/", ContentReportCreateView.as_view(), name="content-report-create"),
]
