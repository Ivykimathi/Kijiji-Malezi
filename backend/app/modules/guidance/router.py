from fastapi import APIRouter, Depends, Query

from ..accounts.deps import require_user
from . import service

router = APIRouter(prefix="/guidance", tags=["Resources and newborn guidance"])


@router.get("/library")
def library(
    topic: str = Query(default="", max_length=40),
    age: str = Query(default="", max_length=40),
    user=Depends(require_user)
):
    del user
    return service.library(topic, age)


@router.get("/child")
def child_plan(user=Depends(require_user)):
    return service.child_plan(user)
