from django.utils import timezone

from .models import ExpertProfile, QASession


def session_accepts_questions(session: QASession, *, at=None) -> bool:
    """Questions remain open until a scheduled session ends."""
    now = at or timezone.now()
    return (
        session.status == QASession.Status.SCHEDULED
        and session.ends_at >= now
        and session.expert.verification_status == ExpertProfile.VerificationStatus.VERIFIED
    )


def user_can_answer_session(user, session: QASession) -> bool:
    """Only the session's currently verified host may submit expert answers."""
    return (
        session.expert.user_id == user.pk
        and session.expert.verification_status == ExpertProfile.VerificationStatus.VERIFIED
        and session.status != QASession.Status.CANCELLED
    )
