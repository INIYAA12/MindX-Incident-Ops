# MindX REST API Contract Specification

**Backend Base URL:** `http://127.0.0.1:8000/api`  
**Interactive OpenAPI UI:** `http://127.0.0.1:8000/docs`

> **Authentication:** All endpoints except `GET /api/health`, `POST /api/auth/login`, and `POST /api/auth/demo-login` require an `Authorization: Bearer <access_token>` header. State-modifying endpoints enforce Role-Based Access Control (`Lead SRE` / `Exam Ops Coordinator`).

---

## 0. Authentication (`/api/auth`)

* `POST /api/auth/login` — Validates credentials (`username`, `password`) and returns an HMAC-SHA256 signed Bearer token + `UserProfile`.
* `POST /api/auth/demo-login` — Issues a demo `Lead SRE` token when `DEMO_AUTH_ENABLED=true`.
* `GET /api/auth/me` — Validates Bearer token and returns the authenticated user's profile (`401` if invalid/revoked).
* `POST /api/auth/logout` — Revokes the current Bearer token.

---

## 1. System Health

### `GET /api/health`
Returns system status, active database connection, and ML/AI engine availability.

* **Response (200 OK):**
```json
{
  "status": "healthy",
  "service": "AI-Powered Exam Portal Root-Cause Analysis System",
  "version": "1.0.0",
  "environment": "development",
  "timestamp": "2026-10-29T15:27:10.645267",
  "database": "sqlite_connected",
  "ml_engine_loaded": true,
  "ai_engine": "Deterministic Rule-Grounded Engine"
}
```

---

## 2. Dashboard

### `GET /api/dashboard/summary`
Returns high-level aggregate telemetry, incident counts, active alerts, and trend points.

* **Response (200 OK):**
```json
{
  "total_monitored_incidents": 60,
  "normal_events_count": 10,
  "anomalous_events_count": 50,
  "critical_alerts_count": 14,
  "warning_alerts_count": 22,
  "active_alerts_count": 36,
  "avg_response_time_ms": 782.4,
  "avg_cpu_usage_pct": 58.6,
  "avg_memory_usage_pct": 62.1,
  "avg_db_query_time_ms": 380.2,
  "avg_network_latency_ms": 110.5,
  "total_errors": 284,
  "root_cause_distribution": {
    "database_bottleneck": 10,
    "cpu_overload": 10,
    "memory_pressure": 10,
    "network_congestion": 10,
    "application_failure": 10,
    "normal": 10
  },
  "recent_trend": [
    {
      "timestamp": "09:15:00",
      "response_time_ms": 1240.0,
      "cpu_usage_pct": 45.0,
      "db_query_time_ms": 1450.0,
      "error_count": 2,
      "root_cause": "database_bottleneck",
      "severity": "critical"
    }
  ],
  "system_health_status": "CRITICAL DEGRADATION"
}
```

---

## 3. Incidents

### `GET /api/incidents`
* **Query Parameters:**
  * `limit` (int, default=100)
  * `severity` (optional: `critical`, `warning`, `healthy`)
  * `root_cause` (optional: `database_bottleneck`, `cpu_overload`, etc.)
* **Response (200 OK):**
```json
{
  "total": 60,
  "items": [
    {
      "incident_id": "INC-2025-0004",
      "timestamp": "2025-02-10T09:04:00",
      "anomaly_detected": true,
      "anomaly_score": 0.942,
      "severity": "critical",
      "status": "investigating",
      "predicted_root_cause": "database_bottleneck",
      "confidence": 0.985,
      "is_uncertain": false,
      "metrics": {
        "active_users": 280,
        "response_time_ms": 1450.0,
        "cpu_usage_pct": 45.0,
        "memory_usage_pct": 62.0,
        "db_query_time_ms": 1650.0,
        "network_latency_ms": 28.0,
        "bandwidth_usage_pct": 42.0,
        "error_count": 3
      },
      "evidence": [
        {
          "metric": "db_query_time_ms",
          "observed_value": 1650.0,
          "threshold": 400.0,
          "difference": 1250.0,
          "severity": "critical",
          "explanation": "Database query latency is critically elevated at 1650.0ms."
        }
      ],
      "alternative_causes": [],
      "recommended_actions": [
        "Check PostgreSQL pg_stat_activity for long-running unindexed queries."
      ],
      "student_complaint": "504 Gateway Timeout while submitting answer.",
      "analysis_source": "ml_plus_rules",
      "data_provenance": "synthetic"
    }
  ]
}
```

### `POST /api/incidents/analyze`
Submits raw telemetry metrics for real-time ML diagnosis.
* **Request Body:**
```json
{
  "incident_id": "INC-SIM-001",
  "metrics": {
    "active_users": 400,
    "response_time_ms": 1150.0,
    "cpu_usage_pct": 96.0,
    "memory_usage_pct": 60.0,
    "db_query_time_ms": 90.0,
    "network_latency_ms": 25.0,
    "bandwidth_usage_pct": 40.0,
    "error_count": 5,
    "student_complaint": "Screen froze on Question 12"
  }
}
```
* **Response (200 OK):** Matching `IncidentResponse` schema with predicted root cause, confidence %, and evidence.

---

## 4. Alerts

### `GET /api/alerts`
* **Query Parameters:** `status` (optional: `active`, `acknowledged`, `resolved`)

### `PATCH /api/alerts/{alert_id}`
* **Request Body:**
```json
{
  "status": "resolved"
}
```

---

## 5. AI Incident Reports

### `GET /api/reports/{incident_id}`
Returns the comprehensive AI incident post-mortem report (generating it on-demand if not already generated).

### `POST /api/reports/generate/{incident_id}`
Forces regeneration of the post-mortem report.

### `GET /api/reports/{incident_id}/pdf`
Generates and streams a printable vector PDF post-mortem (`application/pdf`) via ReportLab.

---

## 6. Incident Triage & Datasets

* `PATCH /api/incidents/{incident_id}/status` — Updates `status` (`open`, `investigating`, `mitigated`, `resolved`) and persists `notes` (`Lead SRE` / `Exam Ops Coordinator`).
* `PATCH /api/incidents/{incident_id}/checklist` — Persists interactive remediation checklist state (`Lead SRE` / `Exam Ops Coordinator`).
* `POST /api/datasets/upload` — Uploads and validates UTF-8 `.csv` telemetry up to 10MB with path-traversal protection (`Lead SRE` only).
* `GET /api/datasets/summary` — Lists indexed dataset files across `raw`, `synthetic`, `processed`, and `uploads`.

---

## 6. Metrics & Apache Logs

### `GET /api/metrics?limit=60`
Returns continuous telemetry time series for trend charting.

### `GET /api/logs?limit=100&status_filter=all`
Returns parsed Apache Combined Log records with status code distribution.
