"""Alert notification and lifecycle management endpoints.

Responsibility: Member 3 - Backend Engineer
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from backend.app.api.auth import get_current_user, require_roles
from backend.app.database import db
from backend.app.schemas.alerts import AlertListResponse, AlertResponse, AlertUpdateStatus
from backend.app.schemas.auth import UserProfile

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])

@router.get("", response_model=AlertListResponse)
def get_alerts(
    status: Optional[str] = None,
    limit: int = Query(default=100, ge=1),
    _user: UserProfile = Depends(get_current_user),
):
    items = db.list_alerts(status=status, limit=limit)
    active_count = sum(1 for a in items if a["status"] == "active")
    return {
        "total": len(items),
        "active_count": active_count,
        "items": items
    }

@router.patch("/{alert_id}", response_model=dict)
def update_alert(
    alert_id: str,
    update: AlertUpdateStatus,
    _user: UserProfile = Depends(require_roles("Lead SRE", "Exam Ops Coordinator")),
):
    if update.status not in ("acknowledged", "resolved", "active"):
        raise HTTPException(status_code=400, detail="Status must be 'acknowledged', 'resolved', or 'active'.")
    
    updated = db.update_alert_status(alert_id, update.status)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Alert '{alert_id}' not found.")
    return {"success": True, "alert_id": alert_id, "status": update.status}
