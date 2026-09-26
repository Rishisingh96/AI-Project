"""HTTP authentication endpoints for the AI Resume Matching API.

This replaces the terminal-only Login.py and Sign_up.py workflow.
"""

import base64
import hashlib
import hmac
import json
import os
from pathlib import Path

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr, Field


router = APIRouter(prefix="/auth", tags=["Authentication"])
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "credentials.json"
ITERATIONS = 600_000


class SignupRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    username: str
    password: str


def _load_users() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        stored = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    # Supports the old single-user credentials.json format during migration.
    return stored if isinstance(stored, list) else [stored]


def _save_users(users: list[dict]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")


def _hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return base64.b64encode(salt).decode(), base64.b64encode(digest).decode()


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(payload: SignupRequest):
    users = _load_users()
    if any(user.get("username", "").lower() == payload.username.lower() for user in users):
        raise HTTPException(status_code=409, detail="Username is already registered.")
    if any(user.get("email", "").lower() == payload.email.lower() for user in users):
        raise HTTPException(status_code=409, detail="Email is already registered.")

    salt, password_hash = _hash_password(payload.password)
    users.append({
        "username": payload.username,
        "email": str(payload.email),
        "password_salt": salt,
        "password_hash": password_hash,
    })
    _save_users(users)
    return {"status": "success", "username": payload.username, "message": "Account created."}


@router.post("/login")
async def login(payload: LoginRequest):
    user = next((u for u in _load_users() if u.get("username", "").lower() == payload.username.lower()), None)
    if not user or "password_salt" not in user or "password_hash" not in user:
        raise HTTPException(status_code=401, detail="Invalid username or password.")
    salt = base64.b64decode(user["password_salt"])
    _, password_hash = _hash_password(payload.password, salt)
    if not hmac.compare_digest(password_hash, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password.")
    return {"status": "success", "username": user["username"], "message": "Login successful."}
