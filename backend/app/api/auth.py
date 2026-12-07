"""Authentication & RBAC endpoints with HMAC-signed session tokens and salted password hashing.

Responsibility: Member 3 - Backend Engineer
"""

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Callable, Dict, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status

from backend.app.core.config import settings
from backend.app.schemas.auth import AuthResponse, LoginRequest, UserProfile

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# Track revoked token IDs (jti) in memory for the active server process
_REVOKED_TOKENS: set[str] = set()


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def _hash_password(password: str, salt: bytes) -> str:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return _b64url_encode(digest)


def _verify_password(password: str, salt: bytes, expected_hash: str) -> bool:
    candidate = _hash_password(password, salt)
    return hmac.compare_digest(candidate, expected_hash)


def _build_demo_user_store() -> Dict[str, dict]:
    """Build local evaluation user store with per-user salted PBKDF2 password hashes."""
    if not settings.DEMO_AUTH_ENABLED:
        return {}

    admin_profile = UserProfile(
        id="usr_01",
        username="sre_admin",
        email="admin@mindx.local",
        full_name="Alex Vance",
        role="Lead SRE",
    )
    coord_profile = UserProfile(
        id="usr_02",
        username="exam_coordinator",
        email="coordinator@mindx.local",
        full_name="Dr. Elena Rostova",
        role="Exam Ops Coordinator",
    )
    eval_profile = UserProfile(
        id="usr_03",
        username="system_evaluator",
        email="evaluator@mindx.local",
        full_name="Hackathon Evaluator",
        role="System Evaluator",
    )

    admin_pw = os.getenv("DEMO_ADMIN_PASSWORD", "ExamOps@2025")
    coord_pw = os.getenv("DEMO_COORDINATOR_PASSWORD", "Proctor#2025")
    eval_pw = os.getenv("DEMO_EVALUATOR_PASSWORD", "DemoEvaluator@2025")

    admin_salt = secrets.token_bytes(16)
    coord_salt = secrets.token_bytes(16)
    eval_salt = secrets.token_bytes(16)

    admin_record = {
        "salt": admin_salt,
        "password_hash": _hash_password(admin_pw, admin_salt),
        "user": admin_profile,
    }
    coord_record = {
        "salt": coord_salt,
        "password_hash": _hash_password(coord_pw, coord_salt),
        "user": coord_profile,
    }
    eval_record = {
        "salt": eval_salt,
        "password_hash": _hash_password(eval_pw, eval_salt),
        "user": eval_profile,
    }

    return {
        "admin@mindx.local": admin_record,
        "sre_admin": admin_record,
        "coordinator@mindx.local": coord_record,
        "exam_coordinator": coord_record,
        "evaluator@mindx.local": eval_record,
        "system_evaluator": eval_record,
    }


USER_STORE: Dict[str, dict] = _build_demo_user_store()


def create_access_token(user: UserProfile) -> str:
    now = int(time.time())
    payload = {
        "jti": secrets.token_hex(12),
        "sub": user.id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "iat": now,
        "exp": now + settings.TOKEN_TTL_SECONDS,
    }
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    sig = hmac.new(
        settings.AUTH_SECRET_KEY.encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()
    return f"{payload_b64}.{_b64url_encode(sig)}"


def decode_and_verify_token(token: str) -> UserProfile:
    try:
        parts = token.split(".")
        if len(parts) != 2:
            raise ValueError("Malformed token")
        payload_b64, sig_b64 = parts
        expected_sig = hmac.new(
            settings.AUTH_SECRET_KEY.encode("utf-8"),
            payload_b64.encode("ascii"),
            hashlib.sha256,
        ).digest()
        if not hmac.compare_digest(_b64url_encode(expected_sig), sig_b64):
            raise ValueError("Invalid token signature")

        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
        if payload.get("jti") in _REVOKED_TOKENS:
            raise ValueError("Token has been revoked")
        if int(payload.get("exp", 0)) < int(time.time()):
            raise ValueError("Token has expired")

        return UserProfile(
            id=payload["sub"],
            username=payload["username"],
            email=payload["email"],
            full_name=payload["full_name"],
            role=payload["role"],
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def _extract_bearer_token(authorization: Optional[str]) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a valid Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return authorization.removeprefix("Bearer ").strip()


def get_current_user(authorization: Optional[str] = Header(None)) -> UserProfile:
    token = _extract_bearer_token(authorization)
    return decode_and_verify_token(token)


def require_roles(*allowed_roles: str) -> Callable[[UserProfile], UserProfile]:
    def _role_guard(current_user: UserProfile = Depends(get_current_user)) -> UserProfile:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{current_user.role}' is not authorized for this action.",
            )
        return current_user

    return _role_guard


@router.post("/login", response_model=AuthResponse)
def login(req: LoginRequest):
    uname = req.username.strip().lower()
    user_record = USER_STORE.get(uname)

    if not user_record or not _verify_password(
        req.password, user_record["salt"], user_record["password_hash"]
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    user = user_record["user"]
    token = create_access_token(user)
    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user=user,
        message="Login successful",
    )


@router.post("/demo-login", response_model=AuthResponse)
def demo_login():
    """Issues a signed session token for local hackathon/portfolio evaluation when enabled."""
    if not settings.DEMO_AUTH_ENABLED or "admin@mindx.local" not in USER_STORE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo login is disabled in this environment.",
        )
    user = USER_STORE["admin@mindx.local"]["user"]
    token = create_access_token(user)
    return AuthResponse(
        access_token=token,
        token_type="bearer",
        user=user,
        message="Demo login successful",
    )


@router.get("/me", response_model=UserProfile)
def get_me(current_user: UserProfile = Depends(get_current_user)):
    return current_user


@router.post("/logout")
def logout(authorization: Optional[str] = Header(None)):
    if authorization and authorization.startswith("Bearer "):
        token = authorization.removeprefix("Bearer ").strip()
        try:
            payload_b64 = token.split(".")[0]
            payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
            if jti := payload.get("jti"):
                _REVOKED_TOKENS.add(jti)
        except Exception:
            pass
    return {"status": "success", "message": "Logged out successfully"}
