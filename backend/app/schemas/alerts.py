"""Pydantic schemas for System Alerts.

Responsibility: Member 3 - Backend Engineer
"""

from typing import Optional, List
from pydantic import BaseModel

class AlertResponse(BaseModel):
    alert_id: str
    incident_id: Optional[str] = None
    timestamp: str
    severity: str # critical, warning, info
    title: str
    message: str
    status: str # active, acknowledged, resolved
    metric_trigger: Optional[str] = None

class AlertUpdateStatus(BaseModel):
    status: str # acknowledged, resolved

class AlertListResponse(BaseModel):
    total: int
    active_count: int
    items: List[AlertResponse]
