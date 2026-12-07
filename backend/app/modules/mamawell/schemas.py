from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel, Field, field_validator

Mood = Literal["Calm", "Tired", "Heavy", "Hopeful", "Unsteady"]


class CheckInInput(BaseModel):
    mood: Mood
    note: str = Field(default="", max_length=500)
    recorded_on: date

    @field_validator("note")
    @classmethod
    def clean_note(cls, value: str) -> str:
        return value.strip()

    @field_validator("recorded_on")
    @classmethod
    def not_in_the_future(cls, value: date) -> date:
        if value > date.today() + timedelta(days=1):
            raise ValueError("Choose today or an earlier day.")
        return value


class QuestionInput(BaseModel):
    body: str = Field(min_length=5, max_length=500)

    @field_validator("body")
    @classmethod
    def clean_body(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 5:
            raise ValueError("Write a little more so the host knows what you are asking.")
        return value


class StoryInput(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    body: str = Field(min_length=5, max_length=1200)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Give the story a short title.")
        return value

    @field_validator("body")
    @classmethod
    def clean_body(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 5:
            raise ValueError("Write a few words about what happened.")
        return value


class StoryReplyInput(BaseModel):
    body: str = Field(min_length=2, max_length=800)

    @field_validator("body")
    @classmethod
    def clean_body(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Write a short reply.")
        return value


class ReplyInput(BaseModel):
    body: str = Field(min_length=2, max_length=800)

    @field_validator("body")
    @classmethod
    def clean_body(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Write a short reply.")
        return value
