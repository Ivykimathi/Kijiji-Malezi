from fastapi import APIRouter, Query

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
def get_circles():
    return service.list_circles()


@router.post("/circles", status_code=201)
def create_circle(payload: CreateCircleInput):
    return service.create_circle(
        payload.creator_name,
        payload.name,
        payload.stage,
        payload.description,
        payload.welcome_message
    )


@router.post("/circles/{circle_id}/join", status_code=201)
def join_circle(circle_id: str, payload: JoinCircleInput):
    return service.join_circle(circle_id, payload.display_name)


@router.get("/circles/{circle_id}/posts")
def get_posts(circle_id: str):
    return service.list_posts(circle_id)


@router.post("/circles/{circle_id}/posts", status_code=201)
def create_post(circle_id: str, payload: CreatePostInput):
    return service.create_post(
        circle_id,
        payload.author_name,
        payload.title,
        payload.body,
        payload.post_type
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
def get_moderation_reports():
    return service.list_moderation_reports()


@router.patch("/moderation/reports/{report_id}")
def resolve_moderation_report(report_id: int, payload: ResolveReportInput):
    return service.resolve_report(report_id, payload.moderator_name, payload.action)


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
