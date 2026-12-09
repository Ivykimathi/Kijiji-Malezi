from fastapi import APIRouter, Depends, Query

from ..accounts.deps import optional_user, require_user
from . import service
from .schemas import CreateRequestInput, CreateResourceInput, UpdateRequestStatusInput

router = APIRouter(tags=["Mama Share"])


@router.get("/resources")
def get_resources(
    category: str | None = Query(default=None, max_length=30),
    access: str = Query(default="open", pattern="^(open|village)$"),
    user=Depends(optional_user)
):
    return service.list_resources(category, access, user["name"] if user else None)


@router.post("/resources", status_code=201)
def create_resource(payload: CreateResourceInput):
    return service.create_resource(
        payload.owner_name,
        payload.title,
        payload.category,
        payload.condition,
        payload.description,
        payload.location,
        payload.offer_type,
        payload.price_kes
    )


@router.post("/resources/{resource_id}/requests", status_code=201)
def create_request(resource_id: int, payload: CreateRequestInput, user=Depends(optional_user)):
    name = user["name"] if user else payload.requester_name
    return service.create_request(resource_id, name, payload.note, user["id"] if user else None)


@router.put("/resources/{resource_id}/save")
def save_resource(resource_id: int, user=Depends(require_user), saved: bool = Query(default=True)):
    return service.save_resource(user, resource_id, saved)


@router.get("/saved")
def saved_resources(user=Depends(require_user)):
    return service.list_saved(user)


@router.get("/requests")
def get_requests(display_name: str = Query(min_length=1, max_length=50)):
    return service.list_requests(display_name.strip())


@router.patch("/requests/{request_id}/status")
def update_request_status(request_id: int, payload: UpdateRequestStatusInput):
    return service.update_request_status(
        request_id, payload.actor_name, payload.status, payload.handover_note, payload.delivery
    )
