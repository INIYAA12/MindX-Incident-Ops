"""Pydantic schemas for Incident data and analysis requests/responses.

Responsibility: Member 3 - Backend Engineer
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class MetricInput(BaseModel):
    active_users: int = Field(default=150, ge=0)
    response_time_ms: float = Field(default=220.0, ge=0.0)
    cpu_usage_pct: float = Field(default=45.0, ge=0.0, le=100.0)
    memory_usage_pct: float = Field(default=55.0, ge=0.0, le=100.0)
    db_query_time_ms: float = Field(default=85.0, ge=0.0)
    network_latency_ms: float = Field(default=30.0, ge=0.0)
    bandwidth_usage_pct: float = Field(default=40.0, ge=0.0, le=100.0)
    error_count: int = Field(default=0, ge=0)
    student_complaint: Optional[str] = None

class EvidenceItem(BaseModel):
    metric: str
    observed_value: float
    threshold: Optional[float] = None
    difference: Optional[float] = None
    severity: Optional[str] = "warning"
    explanation: str

class AlternativeCause(BaseModel):
    cause: str
    confidence: float
    margin_difference: float

class AnalyzeRequest(BaseModel):
    incident_id: Optional[str] = None
    timestamp: Optional[str] = None
    metrics: MetricInput
    notes: Optional[str] = None

class UpdateStatusRequest(BaseModel):
    status: str # Open, Investigating, Mitigated, Resolved
    notes: Optional[str] = None
    confirmed_by: Optional[str] = None

class UpdateChecklistRequest(BaseModel):
    checklist: List[Dict[str, Any]]

class IncidentResponse(BaseModel):
    incident_id: str
    timestamp: str
    anomaly_detected: bool
    anomaly_score: float
    severity: str
    status: str
    predicted_root_cause: str
    confidence: Optional[float] = None
    is_uncertain: bool = False
    metrics: Dict[str, Any]
    evidence: List[EvidenceItem]
    alternative_causes: List[AlternativeCause]
    recommended_actions: List[str]
    student_complaint: Optional[str] = None
    resolution_checklist: Optional[List[Dict[str, Any]]] = None
    notes: Optional[str] = None
    analysis_source: str
    data_provenance: str

class IncidentListResponse(BaseModel):
    total: int
    items: List[IncidentResponse]
