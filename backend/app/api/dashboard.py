"""Dashboard summary metrics and aggregate statistics.

Responsibility: Member 3 - Backend Engineer
"""

from fastapi import APIRouter, Depends
from collections import defaultdict
from backend.app.api.auth import get_current_user
from backend.app.database import db
from backend.app.schemas.auth import UserProfile
from backend.app.schemas.metrics import DashboardSummaryResponse

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(_user: UserProfile = Depends(get_current_user)):
    incidents = db.list_incidents(limit=500)
    alerts = db.list_alerts(limit=200)

    total_incidents = len(incidents)
    normal_count = sum(1 for i in incidents if i["predicted_root_cause"] == "normal")
    anomalous_count = sum(1 for i in incidents if i["predicted_root_cause"] != "normal")
    
    crit_alerts = sum(1 for a in alerts if a["severity"] == "critical" and a["status"] == "active")
    warn_alerts = sum(1 for a in alerts if a["severity"] == "warning" and a["status"] == "active")
    active_alerts = crit_alerts + warn_alerts

    root_cause_dist = defaultdict(int)
    for inc in incidents:
        root_cause_dist[inc["predicted_root_cause"]] += 1

    resp_times = []
    cpus = []
    mems = []
    dbs = []
    nets = []
    errors = 0

    trend = []
    for inc in reversed(incidents[:40]):
        m = inc.get("metrics", {})
        r_t = float(m.get("response_time_ms", 180.0))
        c_u = float(m.get("cpu_usage_pct", 35.0))
        m_u = float(m.get("memory_usage_pct", 50.0))
        d_q = float(m.get("db_query_time_ms", 80.0))
        n_l = float(m.get("network_latency_ms", 25.0))
        err = int(m.get("error_count", 0))

        resp_times.append(r_t)
        cpus.append(c_u)
        mems.append(m_u)
        dbs.append(d_q)
        nets.append(n_l)
        errors += err

        trend.append({
            "timestamp": inc["timestamp"][-8:] if "T" in inc["timestamp"] else inc["timestamp"],
            "response_time_ms": round(r_t, 1),
            "cpu_usage_pct": round(c_u, 1),
            "db_query_time_ms": round(d_q, 1),
            "error_count": err,
            "root_cause": inc["predicted_root_cause"],
            "severity": inc["severity"],
        })

    # System Health logic
    if crit_alerts > 0 or (resp_times and (sum(resp_times) / len(resp_times)) > 600):
        health = "CRITICAL DEGRADATION"
    elif warn_alerts > 0 or (resp_times and (sum(resp_times) / len(resp_times)) > 350):
        health = "MODERATE PRESSURE"
    else:
        health = "SYSTEM OPTIMAL"

    return {
        "total_monitored_incidents": total_incidents,
        "normal_events_count": normal_count,
        "anomalous_events_count": anomalous_count,
        "critical_alerts_count": crit_alerts,
        "warning_alerts_count": warn_alerts,
        "active_alerts_count": active_alerts,
        "avg_response_time_ms": round(sum(resp_times) / max(1, len(resp_times)), 1),
        "avg_cpu_usage_pct": round(sum(cpus) / max(1, len(cpus)), 1),
        "avg_memory_usage_pct": round(sum(mems) / max(1, len(mems)), 1),
        "avg_db_query_time_ms": round(sum(dbs) / max(1, len(dbs)), 1),
        "avg_network_latency_ms": round(sum(nets) / max(1, len(nets)), 1),
        "total_errors": errors,
        "root_cause_distribution": dict(root_cause_dist),
        "recent_trend": trend,
        "system_health_status": health,
    }
