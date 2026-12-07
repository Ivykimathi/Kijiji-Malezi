from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, viewsets
from rest_framework.exceptions import ValidationError

from .models import ExpertProfile, ExpertQuestion, MoodEntry, QASession
from .permissions import CanAnswerAsVerifiedHost
from .serializers import ExpertAnswerSerializer, ExpertQuestionSerializer, MoodEntrySerializer, QASessionSerializer
from .services import session_accepts_questions


class MoodEntryViewSet(viewsets.ModelViewSet):
    """CRUD only over the authenticated owner's private check-ins."""

    queryset = MoodEntry.objects.all()
    serializer_class = MoodEntrySerializer
    permission_classes = (permissions.IsAuthenticated,)
    http_method_names = ("get", "post", "patch", "delete", "head", "options")

    def get_queryset(self):
        return MoodEntry.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class QASessionListView(generics.ListAPIView):
    serializer_class = QASessionSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return QASession.objects.filter(
            expert__verification_status=ExpertProfile.VerificationStatus.VERIFIED,
            status__in=(QASession.Status.SCHEDULED, QASession.Status.COMPLETED),
        ).select_related("expert", "expert__user")


class SessionQuestionListCreateView(generics.ListCreateAPIView):
    serializer_class = ExpertQuestionSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_session(self):
        return get_object_or_404(
            QASession.objects.select_related("expert"),
            pk=self.kwargs["session_pk"],
            expert__verification_status=ExpertProfile.VerificationStatus.VERIFIED,
            status__in=(QASession.Status.SCHEDULED, QASession.Status.COMPLETED),
        )

    def get_queryset(self):
        return ExpertQuestion.objects.filter(session=self.get_session()).select_related("author").prefetch_related("answers__author__expert_profile")

    def perform_create(self, serializer):
        session = self.get_session()
        if not session_accepts_questions(session):
            raise ValidationError({"session": "This session is no longer accepting questions."})
        serializer.save(session=session, author=self.request.user)


class QuestionAnswerListCreateView(generics.ListCreateAPIView):
    serializer_class = ExpertAnswerSerializer
    permission_classes = (permissions.IsAuthenticated, CanAnswerAsVerifiedHost)

    def get_question(self):
        return get_object_or_404(
            ExpertQuestion.objects.select_related("session__expert", "session__expert__user"),
            pk=self.kwargs["question_pk"],
            session__status__in=(QASession.Status.SCHEDULED, QASession.Status.COMPLETED),
        )

    def get_queryset(self):
        return self.get_question().answers.select_related("author", "author__expert_profile")

    def perform_create(self, serializer):
        question = self.get_question()
        if not session_accepts_questions(question.session) and question.session.status != QASession.Status.COMPLETED:
            raise ValidationError({"session": "This session is not accepting expert answers."})
        serializer.save(question=question, author=self.request.user)
