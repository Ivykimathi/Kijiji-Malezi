from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, field_validator


def clean_text(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("This field cannot be blank.")
    return value


class JoinCircleInput(BaseModel):
    display_name: str = Field(min_length=1, max_length=50)

    @field_validator("display_name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return clean_text(value)


class CreateCircleInput(BaseModel):
    creator_name: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=3, max_length=60)
    stage: Literal["Pregnancy", "Postpartum", "First-time parents", "All stages", "Fathers & partners"]
    description: str = Field(min_length=5, max_length=300)
    welcome_message: str = Field(
        default="Mothers, fathers, and caregivers are welcome here.",
        max_length=200
    )
    visibility: Literal["public", "private"] = "public"

    @field_validator("creator_name", "name", "description")
    @classmethod
    def normalize_required_text(cls, value: str) -> str:
        return clean_text(value)

    @field_validator("welcome_message")
    @classmethod
    def normalize_welcome_message(cls, value: str) -> str:
        return clean_text(value)


class CreatePostInput(BaseModel):
    author_name: str = Field(min_length=1, max_length=50)
    post_type: Literal["story", "question", "advice"] = "story"
    title: str = Field(min_length=3, max_length=100)
    body: str = Field(min_length=5, max_length=1200)

    @field_validator("author_name", "title", "body")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        return clean_text(value)


class CreateCommentInput(BaseModel):
    author_name: str = Field(min_length=1, max_length=50)
    body: str = Field(min_length=1, max_length=500)

    @field_validator("author_name", "body")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        return clean_text(value)


class CreateEventInput(BaseModel):
    host_name: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(default="", max_length=800)
    starts_at: datetime
    event_format: Literal["Online", "In person"]
    location: str = Field(min_length=2, max_length=120)

    @field_validator("host_name", "title", "location")
    @classmethod
    def normalize_required_text(cls, value: str) -> str:
        return clean_text(value)

    @field_validator("description")
    @classmethod
    def normalize_description(cls, value: str) -> str:
        return value.strip()

    @field_validator("starts_at")
    @classmethod
    def require_future_timezone_aware_time(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Choose a date and time with a timezone.")
        value = value.astimezone(timezone.utc)
        if value <= datetime.now(timezone.utc):
            raise ValueError("Choose a future date and time.")
        return value


class EventRsvpInput(BaseModel):
    display_name: str = Field(min_length=1, max_length=50)

    @field_validator("display_name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return clean_text(value)


class ReportContentInput(BaseModel):
    reporter_name: str = Field(min_length=1, max_length=50)
    reason: Literal["spam", "harassment", "unsafe_advice", "other"]
    details: str = Field(default="", max_length=500)

    @field_validator("reporter_name")
    @classmethod
    def normalize_reporter_name(cls, value: str) -> str:
        return clean_text(value)

    @field_validator("details")
    @classmethod
    def normalize_report_details(cls, value: str) -> str:
        return value.strip()


class ResolveReportInput(BaseModel):
    moderator_name: str = Field(min_length=1, max_length=50)
    action: Literal["hide", "dismiss"]

    @field_validator("moderator_name")
    @classmethod
    def normalize_moderator_name(cls, value: str) -> str:
        return clean_text(value)
