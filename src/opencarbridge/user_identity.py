"""Fail-closed user authentication for the local backend prototype."""
import hashlib
import hmac
import os
from typing import Self

from fastapi import Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError, model_validator


class UserCredential(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(min_length=1)
    token_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    vehicle_ids: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_identity(self) -> Self:
        if not self.user_id.strip() or len(set(self.vehicle_ids)) != len(self.vehicle_ids):
            raise ValueError("Invalid user credential")
        if any(not vehicle_id.strip() for vehicle_id in self.vehicle_ids):
            raise ValueError("Invalid user credential")
        return self


class UserIdentity(BaseModel):
    user_id: str
    vehicle_ids: frozenset[str]


_CREDENTIALS: TypeAdapter[list[UserCredential]] = TypeAdapter(list[UserCredential])


def _configured_users() -> list[UserCredential]:
    value = os.getenv("OCB_USER_CREDENTIALS_JSON")
    if not value:
        raise HTTPException(status_code=503, detail="User authentication unavailable")
    try:
        users: list[UserCredential] = _CREDENTIALS.validate_json(value)
    except ValidationError:
        raise HTTPException(status_code=503, detail="User authentication unavailable") from None
    user_ids = [user.user_id for user in users]
    token_digests = [user.token_sha256 for user in users]
    if (
        not users
        or len(set(user_ids)) != len(user_ids)
        or len(set(token_digests)) != len(token_digests)
    ):
        raise HTTPException(status_code=503, detail="User authentication unavailable")
    return users


def authenticate_user(
    authorization: str | None = Header(default=None),
) -> UserIdentity:
    users = _configured_users()
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid user credentials")
    token = authorization.removeprefix("Bearer ")
    candidate = hashlib.sha256(token.encode()).hexdigest()
    matches = [
        user for user in users if hmac.compare_digest(candidate, user.token_sha256)
    ]
    if not token or len(matches) != 1:
        raise HTTPException(status_code=401, detail="Invalid user credentials")
    user = matches[0]
    return UserIdentity(user_id=user.user_id, vehicle_ids=frozenset(user.vehicle_ids))
