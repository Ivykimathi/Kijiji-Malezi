from fastapi import APIRouter, Depends, Query

from ..accounts.deps import optional_user, require_moderator
from . import service
from .schemas import (
    CreateCommentInput,
    CreateCircleInput,
    CreateEventInput,
    CreatePostInput,
    EventRsvpInput,
    JoinCircleInput,
    ReportContentInput,
    ResolveReportInput
)

router = APIRouter(tags=["Kijiji Circles"])


@router.get("/circles")
def get_circles(user=Depends(optional_user)):
    return service.list_circles(user["name"] if user else None)


@router.post("/circles", status_code=201)
def create_circle(payload: CreateCircleInput, user=Depends(optional_user)):
    creator = user["name"] if user else payload.creator_name
    return service.create_circle(
        creator,
        payload.name,
        payload.stage,
        payload.description,
        payload.welcome_message,
        payload.visibility,
        user["id"] if user else None
    )


@router.post("/circles/{circle_id}/join", status_code=201)
def join_circle(circle_id: str, payload: JoinCircleInput, user=Depends(optional_user)):
    name = user["name"] if user else payload.display_name
    return service.join_circle(circle_id, name, user["id"] if user else None)


@router.get("/circles/{circle_id}/posts")
def get_posts(circle_id: str):
    return service.list_posts(circle_id)


@router.post("/circles/{circle_id}/posts", status_code=201)
def create_post(circle_id: str, payload: CreatePostInput, user=Depends(optional_user)):
    author = user["name"] if user else payload.author_name
    return service.create_post(
        circle_id,
        author,
        payload.title,
        payload.body,
        payload.post_type,
        user["id"] if user else None
    )


@router.post("/posts/{post_id}/comments", status_code=201)
def add_comment(post_id: int, payload: CreateCommentInput):
    return service.add_comment(post_id, payload.author_name, payload.body)


@router.post("/posts/{post_id}/reports", status_code=201)
def report_post(post_id: int, payload: ReportContentInput):
    return service.report_content("post", post_id, payload.reporter_name, payload.reason, payload.details)


@router.post("/comments/{comment_id}/reports", status_code=201)
def report_comment(comment_id: int, payload: ReportContentInput):
    return service.report_content("comment", comment_id, payload.reporter_name, payload.reason, payload.details)


@router.get("/moderation/reports")
def get_moderation_reports(_moderator=Depends(require_moderator)):
    return service.list_moderation_reports()


@router.patch("/moderation/reports/{report_id}")
def resolve_moderation_report(report_id: int, payload: ResolveReportInput, moderator=Depends(require_moderator)):
    return service.resolve_report(report_id, moderator["name"], payload.action)


@router.get("/circles/{circle_id}/events")
def get_events(
    circle_id: str,
    display_name: str | None = Query(default=None, max_length=50)
):
    return service.list_events(circle_id, display_name.strip() if display_name else None)


@router.post("/circles/{circle_id}/events", status_code=201)
def create_event(circle_id: str, payload: CreateEventInput):
    return service.create_event(
        circle_id,
        payload.host_name,
        payload.title,
        payload.description,
        payload.starts_at,
        payload.event_format,
        payload.location
    )


@router.post("/events/{event_id}/rsvps", status_code=201)
def rsvp_to_event(event_id: int, payload: EventRsvpInput):
    return service.rsvp_to_event(event_id, payload.display_name)
