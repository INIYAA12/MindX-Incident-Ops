"""Application Configuration and Environment Settings.

Responsibility: Member 3 - Backend Engineer
"""

import os
import secrets
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent

# Load .env from project root if present without overriding explicit OS env vars
load_dotenv(PROJECT_ROOT / ".env", override=False)


def _parse_cors_origins(raw: str | None) -> list[str]:
    default_origins = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]
    if not raw:
        return default_origins
    origins = [o.strip() for o in raw.split(",") if o.strip() and o.strip() != "*"]
    return origins or default_origins


class Settings(BaseModel):
    PROJECT_NAME: str = "AI-Powered Exam Portal Root-Cause Analysis System"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", "8000"))

    # SQLite local by default (use TEST_DATABASE_URL / DATABASE_URL to override)
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", f"sqlite:///{PROJECT_ROOT}/backend/exam_root_cause.db"
    )

    # CORS (explicit origins only; never wildcard with credentials)
    CORS_ORIGINS: list[str] = _parse_cors_origins(os.getenv("CORS_ORIGINS"))

    # Authentication & Session Security
    AUTH_SECRET_KEY: str = os.getenv("AUTH_SECRET_KEY") or secrets.token_urlsafe(32)
    TOKEN_TTL_SECONDS: int = int(os.getenv("TOKEN_TTL_SECONDS", "28800"))
    DEMO_AUTH_ENABLED: bool = (
        os.getenv("DEMO_AUTH_ENABLED", "true" if os.getenv("ENVIRONMENT", "development") != "production" else "false")
        .strip()
        .lower()
        in ("1", "true", "yes")
    )

    # AI / LLM Configuration (Optional Gemini; runs 100% offline without keys)
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    AI_MODEL_NAME: str = os.getenv("AI_MODEL_NAME", "gemini-1.5-flash").strip() or "gemini-1.5-flash"

    # Thresholds
    CPU_THRESHOLD_PCT: float = float(os.getenv("CPU_THRESHOLD_PCT", "85.0"))
    MEMORY_THRESHOLD_PCT: float = float(os.getenv("MEMORY_THRESHOLD_PCT", "85.0"))
    RESPONSE_TIME_THRESHOLD_MS: float = float(os.getenv("RESPONSE_TIME_THRESHOLD_MS", "500.0"))
    DB_QUERY_TIME_THRESHOLD_MS: float = float(os.getenv("DB_QUERY_TIME_THRESHOLD_MS", "400.0"))
    NETWORK_LATENCY_THRESHOLD_MS: float = float(os.getenv("NETWORK_LATENCY_THRESHOLD_MS", "150.0"))
    ERROR_COUNT_THRESHOLD: int = int(os.getenv("ERROR_COUNT_THRESHOLD", "8"))


settings = Settings()
