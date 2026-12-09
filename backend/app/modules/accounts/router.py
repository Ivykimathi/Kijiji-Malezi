from fastapi import APIRouter, Depends, Header

from . import service
from .deps import require_user
from .schemas import (
    CheckoutInput,
    FeatureCircleInput,
    GiftInput,
    JournalInput,
    LoginInput,
    ProfileInput,
    RegisterInput
)

router = APIRouter(tags=["Village accounts"])


def _bearer(authorization: str | None) -> str:
    if not authorization:
        return ""
    _, _, token = authorization.partition(" ")
    return token.strip()


@router.post("/auth/register", status_code=201)
def register(payload: RegisterInput):
    return service.register(
        payload.name,
        payload.email,
        payload.password,
        payload.stage,
        payload.stage_note,
        payload.plan,
        payload.parent_role,
        payload.child_status,
        payload.due_on,
        payload.child_born_on
    )


@router.post("/auth/login")
def login(payload: LoginInput):
    return service.login(payload.email, payload.password)


@router.post("/auth/logout", status_code=204)
def logout(authorization: str | None = Header(default=None)):
    token = _bearer(authorization)
    if token:
        service.logout(token)


@router.get("/me")
def me(user=Depends(require_user)):
    return service.public_user(user)


@router.patch("/me")
def update_me(payload: ProfileInput, user=Depends(require_user)):
    return service.update_profile(
        user,
        payload.name,
        payload.stage,
        payload.stage_note,
        payload.parent_role,
        payload.child_status,
        payload.due_on,
        payload.child_born_on
    )


@router.get("/home")
def home(user=Depends(require_user)):
    return service.home_for(user)


@router.get("/notices")
def notices(user=Depends(require_user)):
    return service.list_notices(user)


@router.post("/notices/{notice_id}/read")
def read_notice(notice_id: int, user=Depends(require_user)):
    return service.mark_notice_read(user, notice_id)


@router.get("/journal")
def journal(user=Depends(require_user)):
    return service.list_journal(user)


@router.post("/journal", status_code=201)
def add_journal(payload: JournalInput, user=Depends(require_user)):
    return service.add_journal(user, payload.title, payload.body, payload.moment_on)


@router.delete("/journal/{entry_id}", status_code=204)
def remove_journal(entry_id: int, user=Depends(require_user)):
    service.delete_journal(user, entry_id)


@router.post("/billing/checkout")
def checkout(payload: CheckoutInput, user=Depends(require_user)):
    return service.subscribe(user, payload.interval)


@router.post("/billing/gift", status_code=201)
def gift(payload: GiftInput, user=Depends(require_user)):
    return service.gift_plus(user, payload.recipient_email)


@router.post("/billing/feature", status_code=201)
def feature(payload: FeatureCircleInput, user=Depends(require_user)):
    return service.feature_circle(user, payload.circle_id)


@router.get("/billing/receipts")
def receipts(user=Depends(require_user)):
    return service.list_receipts(user["id"])
