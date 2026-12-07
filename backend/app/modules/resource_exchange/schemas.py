from typing import Literal

from pydantic import BaseModel, Field, field_validator

ResourceCategory = Literal[
    "Baby clothes",
    "Diapers",
    "Blankets",
    "Baby care",
    "Maternity wear",
    "Feeding"
]
ResourceCondition = Literal["New", "Gently used", "Well loved"]


class CreateResourceInput(BaseModel):
    owner_name: str = Field(min_length=1, max_length=50)
    title: str = Field(min_length=3, max_length=90)
    category: ResourceCategory
    condition: ResourceCondition
    description: str = Field(min_length=5, max_length=500)
    location: str = Field(min_length=2, max_length=80)

    @field_validator("owner_name", "title", "description", "location")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank.")
        return value


class CreateRequestInput(BaseModel):
    requester_name: str = Field(min_length=1, max_length=50)
    note: str = Field(default="", max_length=300)

    @field_validator("requester_name")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("A display name is required.")
        return value

    @field_validator("note")
    @classmethod
    def normalize_note(cls, value: str) -> str:
        return value.strip()


class UpdateRequestStatusInput(BaseModel):
    actor_name: str = Field(min_length=1, max_length=50)
    status: Literal["accepted", "rejected", "cancelled", "collecting", "completed"]
    handover_note: str = Field(default="", max_length=200)

    @field_validator("actor_name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("A display name is required.")
        return value
