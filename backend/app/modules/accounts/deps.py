from fastapi import Depends, Header, HTTPException

from . import service


def optional_user(authorization: str | None = Header(default=None)):
    return service.user_from_authorization(authorization)


def require_user(user=Depends(optional_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Sign in to continue.")
    return user


def require_moderator(user=Depends(require_user)):
    if not user["is_moderator"]:
        raise HTTPException(status_code=403, detail="Only the care desk can review reports.")
    return user
