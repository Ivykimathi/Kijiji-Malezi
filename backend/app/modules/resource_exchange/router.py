from fastapi import APIRouter, Query

from . import service
from .schemas import CreateRequestInput, CreateResourceInput, UpdateRequestStatusInput

router = APIRouter(tags=["Mama Share"])


@router.get("/resources")
def get_resources(category: str | None = Query(default=None, max_length=30)):
    return service.list_resources(category)


@router.post("/resources", status_code=201)
def create_resource(payload: CreateResourceInput):
    return service.create_resource(
        payload.owner_name,
        payload.title,
        payload.category,
        payload.condition,
        payload.description,
        payload.location
    )


@router.post("/resources/{resource_id}/requests", status_code=201)
def create_request(resource_id: int, payload: CreateRequestInput):
    return service.create_request(resource_id, payload.requester_name, payload.note)


@router.get("/requests")
def get_requests(display_name: str = Query(min_length=1, max_length=50)):
    return service.list_requests(display_name.strip())


@router.patch("/requests/{request_id}/status")
def update_request_status(request_id: int, payload: UpdateRequestStatusInput):
    return service.update_request_status(request_id, payload.actor_name, payload.status)
