from fastapi import APIRouter, Depends

from ..accounts.deps import optional_user, require_moderator, require_user
from . import service
from .schemas import CheckInInput, QuestionInput, ReplyInput, StoryInput, StoryReplyInput

router = APIRouter(prefix="/mamawell", tags=["MamaWell"])


@router.get("/checkins")
def checkins(user=Depends(require_user)):
    return service.list_checkins(user)


@router.post("/checkins", status_code=201)
def add_checkin(payload: CheckInInput, user=Depends(require_user)):
    return service.add_checkin(user, payload.mood, payload.note, payload.recorded_on.isoformat())


@router.get("/stories")
def stories():
    return service.list_stories()


@router.post("/stories", status_code=201)
def add_story(payload: StoryInput, user=Depends(require_user)):
    return service.add_story(user, payload.title, payload.body)


@router.post("/stories/{story_id}/replies", status_code=201)
def reply_story(story_id: int, payload: StoryReplyInput, user=Depends(require_user)):
    return service.reply_to_story(user, story_id, payload.body)


@router.get("/sessions")
def sessions():
    return service.list_sessions()


@router.post("/sessions/{session_id}/questions", status_code=201)
def ask(session_id: int, payload: QuestionInput, user=Depends(require_user)):
    return service.ask_question(user, session_id, payload.body)


@router.post("/questions/{question_id}/replies", status_code=201)
def reply(question_id: int, payload: ReplyInput, user=Depends(require_user)):
    return service.reply_to_question(user, question_id, payload.body)


@router.post("/sessions/{session_id}/verify")
def verify(session_id: int, user=Depends(require_moderator)):
    return service.verify_session(user, session_id)


@router.get("/clinicians")
def clinicians(user=Depends(optional_user)):
    return service.list_clinicians(user)


@router.post("/clinicians/{clinician_id}/questions", status_code=201)
def ask_clinician(clinician_id: int, payload: QuestionInput, user=Depends(require_user)):
    return service.ask_clinician(user, clinician_id, payload.body)


@router.post("/clinician-questions/{question_id}/replies", status_code=201)
def reply_clinician(question_id: int, payload: ReplyInput, user=Depends(require_user)):
    return service.reply_to_clinician(user, question_id, payload.body)


@router.post("/clinicians/{clinician_id}/verify")
def verify_clinician(clinician_id: int, user=Depends(require_moderator)):
    return service.verify_clinician(user, clinician_id)


@router.post("/clinicians/{clinician_id}/feature", status_code=201)
def feature_clinician(clinician_id: int, user=Depends(require_user)):
    return service.feature_clinician(user, clinician_id)
