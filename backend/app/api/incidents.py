"""Incident query and real-time analysis endpoints.

Responsibility: Member 3 - Backend Engineer
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from backend.app.api.auth import get_current_user, require_roles
from backend.app.database import db
from backend.app.schemas.auth import UserProfile
from backend.app.schemas.incident import (
    IncidentResponse,
    IncidentListResponse,
    AnalyzeRequest,
    UpdateStatusRequest,
    UpdateChecklistRequest
)
from backend.app.services.analysis_engine import analysis_engine

router = APIRouter(prefix="/api/incidents", tags=["Incidents"])

@router.get("", response_model=IncidentListResponse)
def get_incidents(
    limit: int = Query(default=100, ge=1, le=500),
    severity: Optional[str] = None,
    root_cause: Optional[str] = None,
    _user: UserProfile = Depends(get_current_user),
):
    items = db.list_incidents(limit=limit, severity=severity, root_cause=root_cause)
    return {
        "total": len(items),
        "items": items
    }

@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident_by_id(incident_id: str, _user: UserProfile = Depends(get_current_user)):
    inc = db.get_incident(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found.")
    return inc

@router.patch("/{incident_id}/status", response_model=IncidentResponse)
def update_incident_status_endpoint(
    incident_id: str,
    req: UpdateStatusRequest,
    _user: UserProfile = Depends(require_roles("Lead SRE", "Exam Ops Coordinator")),
):
    inc = db.get_incident(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found.")
    
    # Valid statuses: Open, Investigating, Mitigated, Resolved
    valid_statuses = ["open", "investigating", "mitigated", "resolved"]
    if req.status.lower() not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status '{req.status}'. Must be one of: {valid_statuses}")

    success = db.update_incident_status(incident_id, req.status.lower(), req.notes)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update incident status")
    
    return db.get_incident(incident_id)

@router.patch("/{incident_id}/checklist", response_model=IncidentResponse)
def update_incident_checklist_endpoint(
    incident_id: str,
    req: UpdateChecklistRequest,
    _user: UserProfile = Depends(require_roles("Lead SRE", "Exam Ops Coordinator")),
):
    inc = db.get_incident(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found.")
    
    success = db.update_incident_checklist(incident_id, req.checklist)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update resolution checklist")
    
    return db.get_incident(incident_id)

@router.post("/analyze", response_model=IncidentResponse)
def analyze_incident_metrics(
    req: AnalyzeRequest,
    _user: UserProfile = Depends(get_current_user),
):
    metrics_dict = req.metrics.model_dump()
    student_complaint = metrics_dict.pop("student_complaint", None)

    result = analysis_engine.analyze_incident(
        metrics=metrics_dict,
        incident_id=req.incident_id,
        timestamp=req.timestamp,
        student_complaint=student_complaint,
        provenance="user_submitted_analysis"
    )
    return result
