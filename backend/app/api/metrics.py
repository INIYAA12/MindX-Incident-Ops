"""Monitoring metrics, Apache log stream, and ML metadata endpoints.

Responsibility: Member 2 & Member 3 - Data & Backend Engineering
"""

import json
from pathlib import Path
from fastapi import APIRouter, Depends, Query
from backend.app.api.auth import get_current_user
from backend.app.core.config import PROJECT_ROOT
from backend.app.database import db
from backend.app.schemas.auth import UserProfile
from backend.app.schemas.metrics import ApacheLogListResponse

router = APIRouter(prefix="/api", tags=["Metrics & Logs"])

PARSED_LOG_PATH = PROJECT_ROOT / "data" / "processed" / "parsed_apache_logs.json"
ML_META_PATH = PROJECT_ROOT / "models" / "model_metadata.json"

@router.get("/metrics")
def get_metrics(
    limit: int = Query(default=60, ge=1, le=300),
    _user: UserProfile = Depends(get_current_user),
):
    points = db.get_metrics_series(limit=limit)
    return {
        "count": len(points),
        "data": points
    }

@router.get("/logs", response_model=ApacheLogListResponse)
def get_apache_logs(
    limit: int = Query(default=100, ge=1, le=500),
    status_filter: str = Query(default="all"), # all, 5xx, 4xx, 200
    _user: UserProfile = Depends(get_current_user),
):
    if not PARSED_LOG_PATH.exists():
        return {
            "total": 0,
            "status_distribution": {},
            "items": []
        }

    with open(PARSED_LOG_PATH, "r", encoding="utf-8") as f:
        all_logs = json.load(f)

    status_dist = {}
    for r in all_logs:
        st = str(r["status_code"])
        status_dist[st] = status_dist.get(st, 0) + 1

    filtered = all_logs
    if status_filter == "5xx":
        filtered = [l for l in all_logs if l["status_code"] >= 500]
    elif status_filter == "4xx":
        filtered = [l for l in all_logs if 400 <= l["status_code"] < 500]
    elif status_filter == "200":
        filtered = [l for l in all_logs if l["status_code"] == 200]

    return {
        "total": len(filtered),
        "status_distribution": status_dist,
        "items": filtered[:limit]
    }

@router.get("/ml/metadata")
def get_ml_metadata(_user: UserProfile = Depends(get_current_user)):
    if not ML_META_PATH.exists():
        return {"status": "untrained", "message": "ML model metadata not found."}
    
    with open(ML_META_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
