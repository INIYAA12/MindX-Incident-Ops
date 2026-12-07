"""AI Incident Reports generation, retrieval, and PDF export endpoints.

Responsibility: Incident Intelligence & Report Export Engine
"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
import io

from backend.app.api.auth import get_current_user
from backend.app.database import db
from backend.app.schemas.auth import UserProfile
from backend.app.schemas.reports import IncidentReportResponse
from backend.app.services.ai_intelligence import generate_ai_explanation
from backend.app.services.pdf_generator import generate_incident_report_pdf

router = APIRouter(prefix="/api/reports", tags=["Reports"])


def _ensure_complete_report(incident_id: str) -> dict:
    """Retrieves an existing report or generates an upgraded Phase-3 complete post-mortem."""
    existing = db.get_report(incident_id)
    # Check if report has full Phase 3 fields
    if existing and "problem_identified" in existing and existing.get("problem_identified"):
        return existing

    # Generate complete Phase 3 report
    incident = db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found.")

    report_data = generate_ai_explanation(
        incident_id=incident["incident_id"],
        timestamp=incident["timestamp"],
        metrics=incident["metrics"],
        predicted_cause=incident["predicted_root_cause"],
        confidence=incident["confidence"],
        evidence=incident["evidence"],
        alternative_causes=incident["alternative_causes"],
        student_complaint=incident.get("student_complaint")
    )

    db.save_report(report_data)
    return report_data


@router.get("/{incident_id}", response_model=IncidentReportResponse)
def get_or_generate_report(incident_id: str, _user: UserProfile = Depends(get_current_user)):
    return _ensure_complete_report(incident_id)


@router.post("/generate/{incident_id}", response_model=IncidentReportResponse)
def regenerate_report(incident_id: str, _user: UserProfile = Depends(get_current_user)):
    incident = db.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found.")

    report_data = generate_ai_explanation(
        incident_id=incident["incident_id"],
        timestamp=incident["timestamp"],
        metrics=incident["metrics"],
        predicted_cause=incident["predicted_root_cause"],
        confidence=incident["confidence"],
        evidence=incident["evidence"],
        alternative_causes=incident["alternative_causes"],
        student_complaint=incident.get("student_complaint")
    )

    db.save_report(report_data)
    return report_data


@router.get("/{incident_id}/pdf")
def download_incident_report_pdf(incident_id: str, _user: UserProfile = Depends(get_current_user)):
    """Generates and downloads a clean, professional PDF incident post-mortem."""
    report_data = _ensure_complete_report(incident_id)
    
    try:
        pdf_bytes = generate_incident_report_pdf(report_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate PDF document: {str(e)}")

    filename = f"MindX_Incident_Report_{incident_id}.pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "no-cache"
        }
    )
