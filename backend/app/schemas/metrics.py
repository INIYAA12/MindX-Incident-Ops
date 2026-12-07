"""Pydantic schemas for Metrics telemetry and Dashboard summary.

Responsibility: Member 3 - Backend Engineer
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class MetricPoint(BaseModel):
    timestamp: str
    active_users: int
    response_time_ms: float
    cpu_usage_pct: float
    memory_usage_pct: float
    db_query_time_ms: float
    network_latency_ms: float
    bandwidth_usage_pct: float
    error_count: int

class DashboardSummaryResponse(BaseModel):
    total_monitored_incidents: int
    normal_events_count: int
    anomalous_events_count: int
    critical_alerts_count: int
    warning_alerts_count: int
    active_alerts_count: int
    avg_response_time_ms: float
    avg_cpu_usage_pct: float
    avg_memory_usage_pct: float
    avg_db_query_time_ms: float
    avg_network_latency_ms: float
    total_errors: int
    root_cause_distribution: Dict[str, int]
    recent_trend: List[Dict[str, Any]]
    system_health_status: str

class ApacheLogRecord(BaseModel):
    client_ip: str
    timestamp_iso: str
    http_method: str
    endpoint: str
    status_code: int
    bytes_transferred: int
    response_time_ms: int
    is_error: bool
    error_type: str
    provenance: str

class ApacheLogListResponse(BaseModel):
    total: int
    status_distribution: Dict[str, int]
    items: List[ApacheLogRecord]
