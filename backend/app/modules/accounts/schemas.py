from typing import Literal

from pydantic import BaseModel, Field, field_validator

Stage = Literal["Pregnancy", "Newborn", "First year", "Toddler", "Caregiver"]


def clean_text(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("This field cannot be blank.")
    return value


class RegisterInput(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=3, max_length=120)
    password: str = Field(min_length=8, max_length=80)
    stage: Stage = "Pregnancy"
    stage_note: str = Field(default="", max_length=80)
    plan: Literal["free", "plus"] = "free"

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return clean_text(value)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("Enter a valid email address.")
        return value

    @field_validator("stage_note")
    @classmethod
    def normalize_note(cls, value: str) -> str:
        return value.strip()


class LoginInput(BaseModel):
    email: str = Field(min_length=3, max_length=120)
    password: str = Field(min_length=1, max_length=80)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class ProfileInput(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    stage: Stage | None = None
    stage_note: str | None = Field(default=None, max_length=80)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        return clean_text(value) if value is not None else None

    @field_validator("stage_note")
    @classmethod
    def normalize_note(cls, value: str | None) -> str | None:
        return value.strip() if value is not None else None


class CheckoutInput(BaseModel):
    interval: Literal["month", "year"]


class GiftInput(BaseModel):
    recipient_email: str = Field(min_length=3, max_length=120)

    @field_validator("recipient_email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("Enter the email of the mama you want to gift.")
        return value


class FeatureCircleInput(BaseModel):
    circle_id: str = Field(min_length=1, max_length=80)


class JournalInput(BaseModel):
    title: str = Field(min_length=2, max_length=80)
    body: str = Field(min_length=1, max_length=800)
    moment_on: str = Field(min_length=10, max_length=10)

    @field_validator("title", "body")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        return clean_text(value)

    @field_validator("moment_on")
    @classmethod
    def normalize_day(cls, value: str) -> str:
        value = value.strip()
        parts = value.split("-")
        if len(parts) != 3 or not all(part.isdigit() for part in parts):
            raise ValueError("Choose the day this moment happened.")
        return value
