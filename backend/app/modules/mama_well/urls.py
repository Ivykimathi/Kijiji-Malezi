from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import MoodEntryViewSet, QASessionListView, QuestionAnswerListCreateView, SessionQuestionListCreateView

router = SimpleRouter()
router.register("wellbeing/mood-entries", MoodEntryViewSet, basename="mood-entry")

urlpatterns = [
    path("wellbeing/sessions/", QASessionListView.as_view(), name="qa-session-list"),
    path("wellbeing/sessions/<int:session_pk>/questions/", SessionQuestionListCreateView.as_view(), name="qa-session-questions"),
    path("wellbeing/questions/<int:question_pk>/answers/", QuestionAnswerListCreateView.as_view(), name="qa-question-answers"),
    path("", include(router.urls)),
]
