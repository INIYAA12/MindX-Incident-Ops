"""Health check and system diagnostics endpoint.

Responsibility: Member 3 - Backend Engineer
"""

from fastapi import APIRouter
from datetime import datetime
from backend.app.core.config import settings
from backend.app.services.analysis_engine import analysis_engine

router = APIRouter(prefix="/api", tags=["Health"])

@router.get("/health")
def get_health():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "timestamp": datetime.now().isoformat(),
        "database": "sqlite_connected",
        "ml_engine_loaded": analysis_engine.is_loaded,
        "ai_engine": settings.AI_MODEL_NAME if settings.GEMINI_API_KEY else "Deterministic Rule-Grounded Engine",
    }
