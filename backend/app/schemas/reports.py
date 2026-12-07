"""Pydantic schemas for Enhanced Incident Reports.

Section 6 & 8 Specification:
- Incident Metadata (ID, timestamp, severity, status, affected functionality, predicted cause, confidence, engine)
- Problem Identified (what happened, affected components, detection time, impact)
- Evidence (telemetry + Apache logs; missing values labeled appropriately)
- Likely Root Cause (hypothesis, confirmed vs inferred, alternative causes)
- Immediate Mitigation Actions
- Step-by-Step Resolution (numbered instructions, commands, read-only vs modifying flags, expected results, what to do if differs, risk level, environment)
- Permanent Fix
- How to Verify the Fix (measurable SLA criteria)
- Prevention Strategy
- Expected Outcome
- Risk and Rollback Notes
- Resolution Checklist (6 standard verification stages)
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class TimelineEvent(BaseModel):
    time_offset: str
    phase: str
    description: str
    severity: str

class ResolutionStep(BaseModel):
    step_number: int
    title: str
    action: str
    command: Optional[str] = None
    is_read_only: bool = True
    expected_result: str
    what_if_differs: Optional[str] = None
    risk_level: str = "Low" # Low, Medium, High
    environment: Optional[str] = "Linux / Kubernetes Container"

class VerificationCriterion(BaseModel):
    metric: str
    target_value: str
    current_value: str
    status: str = "pending" # passed, failed, pending

class ChecklistItem(BaseModel):
    id: str
    title: str
    is_completed: bool = False
    completed_at: Optional[str] = None

class IncidentReportResponse(BaseModel):
    report_id: str
    incident_id: str
    generated_at: str
    severity: str
    status: str = "Investigating" # Open, Investigating, Mitigated, Resolved
    affected_functionality: str = "Exam Question Navigation & Submission API"
    
    # 10 Required Report Headings:
    problem_identified: str
    evidence: List[Dict[str, Any]]
    log_evidence: List[Dict[str, Any]] = Field(default_factory=list)
    likely_root_cause: str
    confidence_score: Optional[float] = None
    cause_confirmed: bool = True
    alternative_hypotheses: List[Dict[str, Any]] = Field(default_factory=list)
    
    immediate_actions: List[str]
    step_by_step_resolution: List[ResolutionStep]
    permanent_fix: str
    how_to_verify_fix: List[VerificationCriterion]
    prevention: List[str]
    expected_outcome: str
    risk_and_rollback_notes: str
    
    # Actionable resolution checklist:
    resolution_checklist: List[ChecklistItem] = Field(default_factory=list)
    
    # Metadata & engine info:
    ai_engine: str
    data_provenance: str
    
    # Backward compatibility with existing callers:
    executive_summary: str = ""
    root_cause_diagnosis: str = ""
    student_complaint_impact: Optional[str] = None
    timeline: List[TimelineEvent] = Field(default_factory=list)
    telemetry_evidence: List[Dict[str, Any]] = Field(default_factory=list)
    remediation_roadmap: List[str] = Field(default_factory=list)
