"""Database persistence layer supporting SQLite local development and cloud PostgreSQL.

Responsibility: Member 3 - Backend Engineer
Features:
- Parameterized queries to prevent SQL injection.
- Tables: incidents, alerts, reports, metrics.
- Automatic seeding of initial dataset so dashboard loads rich data instantly.
"""

import os
import sqlite3
import json
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Any, Iterator, List, Optional
from datetime import datetime

from backend.app.core.config import settings

def _resolve_db_path(db_url: Optional[str] = None) -> Path:
    url = db_url or os.getenv("DATABASE_URL") or settings.DATABASE_URL
    path = Path(url.replace("sqlite:///", ""))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


DB_PATH = _resolve_db_path()


def configure_db(db_path: str | Path) -> Path:
    """Reconfigure active SQLite database path (primarily for isolated testing)."""
    global DB_PATH
    DB_PATH = Path(db_path)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return DB_PATH


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # 1. Incidents Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                incident_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                anomaly_detected INTEGER NOT NULL,
                anomaly_score REAL NOT NULL,
                severity TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'investigating',
                predicted_root_cause TEXT NOT NULL,
                confidence REAL,
                is_uncertain INTEGER NOT NULL DEFAULT 0,
                metrics_json TEXT NOT NULL,
                evidence_json TEXT NOT NULL,
                alternative_causes_json TEXT NOT NULL,
                recommended_actions_json TEXT NOT NULL,
                student_complaint TEXT,
                analysis_source TEXT NOT NULL,
                data_provenance TEXT NOT NULL,
                created_at TEXT NOT NULL,
                checklist_json TEXT,
                notes TEXT
            )
        """)

        # 2. Alerts Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                alert_id TEXT PRIMARY KEY,
                incident_id TEXT,
                timestamp TEXT NOT NULL,
                severity TEXT NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                metric_trigger TEXT,
                created_at TEXT NOT NULL
            )
        """)

        # 3. Reports Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                report_id TEXT PRIMARY KEY,
                incident_id TEXT NOT NULL,
                generated_at TEXT NOT NULL,
                executive_summary TEXT NOT NULL,
                root_cause_diagnosis TEXT NOT NULL,
                student_complaint_impact TEXT,
                timeline_json TEXT NOT NULL,
                telemetry_evidence_json TEXT NOT NULL,
                alternative_hypotheses_json TEXT NOT NULL,
                remediation_roadmap_json TEXT NOT NULL,
                ai_engine TEXT NOT NULL,
                data_provenance TEXT NOT NULL,
                report_data_json TEXT
            )
        """)

        # 4. Metrics Time Series
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                active_users INTEGER NOT NULL,
                response_time_ms REAL NOT NULL,
                cpu_usage_pct REAL NOT NULL,
                memory_usage_pct REAL NOT NULL,
                db_query_time_ms REAL NOT NULL,
                network_latency_ms REAL NOT NULL,
                bandwidth_usage_pct REAL NOT NULL,
                error_count INTEGER NOT NULL,
                root_cause TEXT
            )
        """)

        # Schema migrations for existing databases
        try:
            cursor.execute("ALTER TABLE incidents ADD COLUMN checklist_json TEXT")
        except sqlite3.OperationalError:
            pass # column already exists

        try:
            cursor.execute("ALTER TABLE reports ADD COLUMN report_data_json TEXT")
        except sqlite3.OperationalError:
            pass # column already exists

        try:
            cursor.execute("ALTER TABLE incidents ADD COLUMN notes TEXT")
        except sqlite3.OperationalError:
            pass # column already exists

        conn.commit()

# --- Repository Methods ---

def count_incidents() -> int:
    with get_connection() as conn:
        return int(conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0])


def count_metrics() -> int:
    with get_connection() as conn:
        return int(conn.execute("SELECT COUNT(*) FROM metrics").fetchone()[0])

def save_incident(data: Dict[str, Any]) -> str:
    with get_connection() as conn:
        cursor = conn.cursor()
        now_iso = datetime.now().isoformat()
        checklist_data = data.get("resolution_checklist")
        checklist_str = json.dumps(checklist_data) if checklist_data is not None else None
        cursor.execute("""
            INSERT OR REPLACE INTO incidents (
                incident_id, timestamp, anomaly_detected, anomaly_score,
                severity, status, predicted_root_cause, confidence,
                is_uncertain, metrics_json, evidence_json,
                alternative_causes_json, recommended_actions_json,
                student_complaint, analysis_source, data_provenance, created_at, checklist_json, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["incident_id"],
            data["timestamp"],
            1 if data.get("anomaly_detected") else 0,
            float(data.get("anomaly_score", 0.0)),
            data.get("severity", "warning"),
            data.get("status", "investigating"),
            data.get("predicted_root_cause", "normal"),
            data.get("confidence"),
            1 if data.get("is_uncertain") else 0,
            json.dumps(data.get("metrics", {})),
            json.dumps(data.get("evidence", [])),
            json.dumps(data.get("alternative_causes", [])),
            json.dumps(data.get("recommended_actions", [])),
            data.get("student_complaint"),
            data.get("analysis_source", "ml_plus_rules"),
            data.get("data_provenance", "synthetic"),
            now_iso,
            checklist_str,
            data.get("notes")
        ))
        conn.commit()
    return data["incident_id"]

def update_incident_status(incident_id: str, status: str, notes: Optional[str] = None) -> bool:
    with get_connection() as conn:
        cursor = conn.cursor()
        if notes is not None:
            cursor.execute(
                "UPDATE incidents SET status = ?, notes = ? WHERE incident_id = ?",
                (status, notes, incident_id),
            )
        else:
            cursor.execute("UPDATE incidents SET status = ? WHERE incident_id = ?", (status, incident_id))
        conn.commit()
        return cursor.rowcount > 0

def update_incident_checklist(incident_id: str, checklist: List[Dict[str, Any]]) -> bool:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE incidents SET checklist_json = ? WHERE incident_id = ?", (json.dumps(checklist), incident_id))
        conn.commit()
        return cursor.rowcount > 0

def get_incident(incident_id: str) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM incidents WHERE incident_id = ?", (incident_id,))
        row = cursor.fetchone()
        if not row:
            return None
        return _row_to_incident_dict(row)

def list_incidents(limit: int = 100, severity: Optional[str] = None, root_cause: Optional[str] = None) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        query = "SELECT * FROM incidents WHERE 1=1"
        params = []
        if severity:
            query += " AND severity = ?"
            params.append(severity)
        if root_cause:
            query += " AND predicted_root_cause = ?"
            params.append(root_cause)
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        cursor.execute(query, params)
        return [_row_to_incident_dict(r) for r in cursor.fetchall()]

def _row_to_incident_dict(row: sqlite3.Row) -> Dict[str, Any]:
    checklist_raw = None
    notes_val = None
    try:
        checklist_raw = row["checklist_json"]
    except (IndexError, KeyError):
        pass
    try:
        notes_val = row["notes"]
    except (IndexError, KeyError):
        pass

    return {
        "incident_id": row["incident_id"],
        "timestamp": row["timestamp"],
        "anomaly_detected": bool(row["anomaly_detected"]),
        "anomaly_score": row["anomaly_score"],
        "severity": row["severity"],
        "status": row["status"],
        "predicted_root_cause": row["predicted_root_cause"],
        "confidence": row["confidence"],
        "is_uncertain": bool(row["is_uncertain"]),
        "metrics": json.loads(row["metrics_json"]),
        "evidence": json.loads(row["evidence_json"]),
        "alternative_causes": json.loads(row["alternative_causes_json"]),
        "recommended_actions": json.loads(row["recommended_actions_json"]),
        "student_complaint": row["student_complaint"],
        "resolution_checklist": json.loads(checklist_raw) if checklist_raw else None,
        "notes": notes_val,
        "analysis_source": row["analysis_source"],
        "data_provenance": row["data_provenance"]
    }

def save_alert(alert: Dict[str, Any]) -> str:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO alerts (
                alert_id, incident_id, timestamp, severity, title, message, status, metric_trigger, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            alert["alert_id"],
            alert.get("incident_id"),
            alert["timestamp"],
            alert["severity"],
            alert["title"],
            alert["message"],
            alert.get("status", "active"),
            alert.get("metric_trigger"),
            datetime.now().isoformat()
        ))
        conn.commit()
    return alert["alert_id"]

def list_alerts(status: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        query = "SELECT * FROM alerts WHERE 1=1"
        params = []
        if status:
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        cursor.execute(query, params)
        return [dict(r) for r in cursor.fetchall()]

def update_alert_status(alert_id: str, new_status: str) -> bool:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE alerts SET status = ? WHERE alert_id = ?", (new_status, alert_id))
        conn.commit()
        return cursor.rowcount > 0

def save_report(report: Dict[str, Any]) -> str:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO reports (
                report_id, incident_id, generated_at, executive_summary,
                root_cause_diagnosis, student_complaint_impact, timeline_json,
                telemetry_evidence_json, alternative_hypotheses_json,
                remediation_roadmap_json, ai_engine, data_provenance, report_data_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            report["report_id"],
            report["incident_id"],
            report["generated_at"],
            report.get("executive_summary") or report.get("problem_identified", ""),
            report.get("root_cause_diagnosis") or report.get("likely_root_cause", ""),
            report.get("student_complaint_impact"),
            json.dumps(report.get("timeline", [])),
            json.dumps(report.get("telemetry_evidence", report.get("evidence", []))),
            json.dumps(report.get("alternative_hypotheses", [])),
            json.dumps(report.get("remediation_roadmap", report.get("immediate_actions", []))),
            report.get("ai_engine", "MindX Engine"),
            report.get("data_provenance", "Telemetry Grounded"),
            json.dumps(report)
        ))
        conn.commit()
    return report["report_id"]

def get_report(incident_id: str) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM reports WHERE incident_id = ? ORDER BY generated_at DESC LIMIT 1", (incident_id,))
        row = cursor.fetchone()
        if not row:
            return None
        
        # If full report_data_json exists, return it
        try:
            if "report_data_json" in row.keys() and row["report_data_json"]:
                data = json.loads(row["report_data_json"])
                if isinstance(data, dict) and "problem_identified" in data:
                    return data
        except Exception:
            pass

        return {
            "report_id": row["report_id"],
            "incident_id": row["incident_id"],
            "generated_at": row["generated_at"],
            "executive_summary": row["executive_summary"],
            "root_cause_diagnosis": row["root_cause_diagnosis"],
            "student_complaint_impact": row["student_complaint_impact"],
            "timeline": json.loads(row["timeline_json"]),
            "telemetry_evidence": json.loads(row["telemetry_evidence_json"]),
            "alternative_hypotheses": json.loads(row["alternative_hypotheses_json"]),
            "remediation_roadmap": json.loads(row["remediation_roadmap_json"]),
            "ai_engine": row["ai_engine"],
            "data_provenance": row["data_provenance"]
        }

def get_metrics_series(limit: int = 120) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM metrics ORDER BY timestamp DESC LIMIT ?", (limit,))
        rows = cursor.fetchall()
        # Return in ascending chronological order for charts
        return [dict(r) for r in reversed(rows)]
