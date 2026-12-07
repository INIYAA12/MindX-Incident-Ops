"""FastAPI Main Application Entry Point.

System: AI-Powered Exam Portal Slowdown Root-Cause Analysis System
Responsibility: Member 3 - Backend Engineer (Collaborating with ML, Data & AI Engineers)
"""

import csv
import json
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings, PROJECT_ROOT
from backend.app.database import db
from backend.app.services.analysis_engine import analysis_engine
from backend.app.api import health, dashboard, incidents, alerts, reports, metrics, datasets, auth

def seed_database_if_empty():
    """Seeds the SQLite database with initial synthetic records and complaints for demo readiness."""
    if db.count_incidents() > 0 or db.count_metrics() > 0:
        return

    csv_path = PROJECT_ROOT / "data" / "synthetic" / "realistic_exam_incidents.csv"
    complaints_path = PROJECT_ROOT / "data" / "synthetic" / "student_complaints.json"
    
    if not csv_path.exists():
        print("[Database] Synthetic CSV not found; skipping automatic seed.")
        return

    complaints_map = {}
    if complaints_path.exists():
        with open(complaints_path, "r", encoding="utf-8") as f:
            for item in json.load(f):
                complaints_map[item["incident_id"]] = item["student_complaint_redacted"]

    print("[Database] Seeding initial incident and telemetry data...")
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        records = list(reader)

    # Ingest representative set across various failure types and normal states
    sampled = records[:120]
    with db.get_connection() as conn:
        cursor = conn.cursor()
        for r in sampled:
            # Insert into metrics time series
            cursor.execute("""
                INSERT INTO metrics (
                    timestamp, active_users, response_time_ms, cpu_usage_pct,
                    memory_usage_pct, db_query_time_ms, network_latency_ms,
                    bandwidth_usage_pct, error_count, root_cause
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                r["timestamp"], int(r["active_users"]), float(r["response_time_ms"]),
                float(r["cpu_usage_pct"]), float(r["memory_usage_pct"]),
                float(r["db_query_time_ms"]), float(r["network_latency_ms"]),
                float(r["bandwidth_usage_pct"]), int(r["error_count"]), r["root_cause"]
            ))
        conn.commit()

    # Analyze first 50 through the ML engine to generate realistic incidents & alerts
    for r in sampled[:60]:
        metric_dict = {
            "active_users": int(r["active_users"]),
            "response_time_ms": float(r["response_time_ms"]),
            "cpu_usage_pct": float(r["cpu_usage_pct"]),
            "memory_usage_pct": float(r["memory_usage_pct"]),
            "db_query_time_ms": float(r["db_query_time_ms"]),
            "network_latency_ms": float(r["network_latency_ms"]),
            "bandwidth_usage_pct": float(r["bandwidth_usage_pct"]),
            "error_count": int(r["error_count"]),
        }
        inc_id = r["incident_id"]
        complaint = complaints_map.get(inc_id)

        analysis_engine.analyze_incident(
            metrics=metric_dict,
            incident_id=inc_id,
            timestamp=r["timestamp"],
            student_complaint=complaint,
            provenance="synthetic_seed"
        )

    print(f"[Database] Successfully seeded {len(sampled)} metrics and initialized demo incidents.")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup:
    print(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}...")
    db.init_db()
    analysis_engine.load_models()
    seed_database_if_empty()
    yield
    # Shutdown:
    print("Application shutdown complete.")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Intelligent root-cause diagnosis platform for university online examination slowdowns.",
    lifespan=lifespan
)

# CORS Middleware (restricted to configured origins)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# Mount Routers
app.include_router(health.router)
app.include_router(dashboard.router)
app.include_router(incidents.router)
app.include_router(alerts.router)
app.include_router(reports.router)
app.include_router(metrics.router)
app.include_router(datasets.router)
app.include_router(auth.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
