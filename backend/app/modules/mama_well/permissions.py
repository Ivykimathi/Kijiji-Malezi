from rest_framework.permissions import BasePermission

from .models import ExpertQuestion
from .services import user_can_answer_session


class CanAnswerAsVerifiedHost(BasePermission):
    message = "Only the verified expert hosting this session may submit an expert answer."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in {"GET", "HEAD", "OPTIONS"}:
            return True
        question = ExpertQuestion.objects.filter(pk=view.kwargs.get("question_pk")).select_related("session__expert").first()
        return bool(question and user_can_answer_session(request.user, question.session))
