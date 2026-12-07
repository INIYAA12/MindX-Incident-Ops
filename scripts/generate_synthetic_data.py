"""Synthetic Exam Portal Incident Dataset Generator.

Responsibility: Member 2 - Data Engineer
Produces:
1. Balanced baseline and realistic noisy monitoring metrics CSV.
2. Simulated student exam complaint logs (with personal data redacted/anonymized).
3. Realistic Apache HTTP server access logs reflecting normal and incident periods.

Data Provenance:
- All generated records are strictly synthetic simulations for hackathon prototyping
  and ML testing. They do NOT represent real student or campus surveillance data.
"""

import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

SEED = 42
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
SYNTHETIC_DIR = DATA_DIR / "synthetic"

CATEGORIES = [
    "normal",
    "cpu_overload",
    "memory_pressure",
    "database_bottleneck",
    "network_congestion",
    "application_failure",
]

FIELDNAMES = [
    "incident_id",
    "timestamp",
    "active_users",
    "response_time_ms",
    "cpu_usage_pct",
    "memory_usage_pct",
    "db_query_time_ms",
    "network_latency_ms",
    "bandwidth_usage_pct",
    "error_count",
    "root_cause",
    "noise_level",
    "is_ambiguous",
]

COMPLAINT_TEMPLATES = {
    "cpu_overload": [
        "System is taking more than 10 seconds to render Question {q}.",
        "Portal feels extremely laggy when navigating between exam sections.",
        "Submit button was spinning for 8 seconds before acknowledging.",
        "Computer lab 3 students reporting unresponsive browser tabs during batch upload."
    ],
    "memory_pressure": [
        "Browser keeps warning of out of memory or tab crashing.",
        "Portal responsiveness degraded progressively during the second hour of exam.",
        "Garbage collection freezes the client exam screen every 2 minutes.",
        "Admin dashboard shows memory warnings on worker node-02."
    ],
    "database_bottleneck": [
        "Error: '504 Gateway Timeout' when attempting to load exam questions table.",
        "Saving my answer to question {q} resulted in 'Database connection pool exhausted'.",
        "Scores and question images failed to load on time.",
        "Received error code DB_TIMEOUT_ERR_402 upon question page transition."
    ],
    "network_congestion": [
        "Network disconnect icon appears intermittently in Main Hall B.",
        "Packet loss noticed while submitting audio/video proctoring stream.",
        "Connection timed out; reconnecting websocket banner shown.",
        "Very high ping (>400ms) between student client and exam server."
    ],
    "application_failure": [
        "Internal Server Error (500) when clicking 'Finish Exam'.",
        "Unhandled exception in auth microservice token verification.",
        "Session abruptly terminated with token invalidation error.",
        "TypeError: undefined is not an object (evaluating studentAnswerPayload)."
    ],
    "normal": [
        "All exam questions loaded smoothly within 200ms.",
        "Routine check: heartbeat ping 28ms, questions submitted successfully.",
        "Proctor check confirmed zero connection drops in Hall A.",
        "System operating normally across all 4 cluster nodes."
    ]
}

def bounded_gauss(rng: random.Random, mean: float, dev: float, low: float, high: float) -> float:
    return round(max(low, min(high, rng.gauss(mean, dev))), 2)

def generate_record(rng: random.Random, index: int, category: str, timestamp: datetime, noisy: bool = False) -> dict:
    noise_mult = 1.0 if not noisy else rng.uniform(0.7, 1.3)
    is_ambiguous = noisy and (rng.random() < 0.15)
    
    # Base normal distributions
    active_users = rng.randint(50, 150)
    response_time = bounded_gauss(rng, 180 * noise_mult, 35, 60, 400)
    cpu = bounded_gauss(rng, 35 * noise_mult, 8, 5, 60)
    memory = bounded_gauss(rng, 50 * noise_mult, 8, 20, 70)
    db_query = bounded_gauss(rng, 80 * noise_mult, 20, 15, 170)
    net_lat = bounded_gauss(rng, 25 * noise_mult, 8, 5, 70)
    bandwidth = bounded_gauss(rng, 35 * noise_mult, 10, 5, 65)
    error_count = rng.randint(0, 2)
    
    # Category injections
    if category == "cpu_overload":
        active_users = rng.randint(250, 650)
        cpu = bounded_gauss(rng, 92 if not noisy else 82, 5, 75, 100)
        response_time = bounded_gauss(rng, 950 * noise_mult, 220, 450, 2200)
        error_count = rng.randint(2, 18)
    elif category == "memory_pressure":
        active_users = rng.randint(200, 500)
        memory = bounded_gauss(rng, 94 if not noisy else 84, 4, 76, 99)
        response_time = bounded_gauss(rng, 880 * noise_mult, 200, 400, 2000)
        error_count = rng.randint(1, 15)
    elif category == "database_bottleneck":
        active_users = rng.randint(100, 400)
        db_query = bounded_gauss(rng, 1100 if not noisy else 650, 250, 380, 2400)
        response_time = bounded_gauss(rng, 1200 * noise_mult, 300, 500, 2500)
        error_count = rng.randint(2, 20)
    elif category == "network_congestion":
        active_users = rng.randint(100, 350)
        net_lat = bounded_gauss(rng, 450 if not noisy else 220, 110, 160, 850)
        bandwidth = bounded_gauss(rng, 93 if not noisy else 80, 5, 68, 100)
        response_time = bounded_gauss(rng, 900 * noise_mult, 240, 400, 2100)
        error_count = rng.randint(1, 12)
    elif category == "application_failure":
        active_users = rng.randint(80, 300)
        response_time = bounded_gauss(rng, 1350 * noise_mult, 350, 500, 2600)
        error_count = rng.randint(25, 120 if not noisy else 60)
        # In application failure, CPU or memory might not be maxed out,
        # but 500 errors spike massively!
        cpu = bounded_gauss(rng, 45, 15, 20, 75)
        memory = bounded_gauss(rng, 58, 12, 30, 80)
        db_query = bounded_gauss(rng, 110, 35, 30, 220)

    # In ambiguous cases, slightly overlap with another signature
    if is_ambiguous:
        if category == "database_bottleneck":
            cpu = bounded_gauss(rng, 72, 6, 60, 85) # High CPU during DB issue
        elif category == "cpu_overload":
            memory = bounded_gauss(rng, 74, 5, 65, 85)

    return {
        "incident_id": f"INC-2025-{index:04d}",
        "timestamp": timestamp.isoformat(timespec="seconds"),
        "active_users": int(active_users),
        "response_time_ms": float(response_time),
        "cpu_usage_pct": float(cpu),
        "memory_usage_pct": float(memory),
        "db_query_time_ms": float(db_query),
        "network_latency_ms": float(net_lat),
        "bandwidth_usage_pct": float(bandwidth),
        "error_count": int(error_count),
        "root_cause": category,
        "noise_level": "noisy" if noisy else "clean",
        "is_ambiguous": is_ambiguous,
    }

def generate_apache_logs(records: list[dict], log_path: Path):
    """Generate Apache Combined Log Format records corresponding to monitoring metrics."""
    endpoints = [
        ("/api/v1/exam/questions", 0.40),
        ("/api/v1/exam/submit", 0.25),
        ("/api/v1/auth/login", 0.15),
        ("/static/exam-portal.bundle.js", 0.10),
        ("/api/v1/student/heartbeat", 0.10),
    ]
    
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/119.0",
    ]

    log_lines = []
    rng = random.Random(SEED + 99)
    
    # Generate ~600 representative log lines spanning different incident phases
    for r in records[:150]:
        t_dt = datetime.fromisoformat(r["timestamp"])
        apache_time = t_dt.strftime("%d/%b/%Y:%H:%M:%S +0530")
        ip = f"10.{rng.randint(10, 50)}.{rng.randint(1, 254)}.{rng.randint(1, 254)}"
        ua = rng.choice(user_agents)
        cause = r["root_cause"]
        
        # Determine status code based on root cause
        if cause == "application_failure":
            status = rng.choices([500, 502, 200, 400], weights=[0.60, 0.20, 0.15, 0.05])[0]
        elif cause == "database_bottleneck":
            status = rng.choices([504, 500, 200], weights=[0.45, 0.15, 0.40])[0]
        elif cause in ("cpu_overload", "network_congestion"):
            status = rng.choices([200, 504, 408], weights=[0.70, 0.20, 0.10])[0]
        else:
            status = 200

        # Endpoint
        endpoint = rng.choices(
            [e[0] for e in endpoints],
            weights=[e[1] for e in endpoints]
        )[0]
        method = "POST" if "submit" in endpoint or "login" in endpoint else "GET"
        resp_bytes = rng.randint(450, 45000) if status == 200 else rng.randint(120, 800)
        resp_ms = int(r["response_time_ms"] * rng.uniform(0.8, 1.2))

        # Format: IP - - [timestamp] "METHOD /endpoint HTTP/1.1" STATUS BYTES "REFERER" "USER_AGENT" RESPONSE_TIME_MS
        line = f'{ip} - - [{apache_time}] "{method} {endpoint} HTTP/1.1" {status} {resp_bytes} "https://exam.campus.edu/portal" "{ua}" {resp_ms}'
        log_lines.append(line)

    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")
    print(f"Generated {len(log_lines)} Apache log entries at {log_path}")

def generate_all_datasets():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    SYNTHETIC_DIR.mkdir(parents=True, exist_ok=True)
    
    rng = random.Random(SEED)
    start_time = datetime(2025, 2, 10, 9, 0, 0)
    
    # 1. Generate 1,800 records (300 per category: 200 clean + 100 realistic noisy)
    records = []
    complaints = []
    idx = 1
    
    # Clean Phase (1,200 records)
    for rep in range(200):
        for cat in CATEGORIES:
            ts = start_time + timedelta(minutes=idx)
            rec = generate_record(rng, idx, cat, ts, noisy=False)
            records.append(rec)
            
            # Associate occasional complaint
            if cat != "normal" and rng.random() < 0.25:
                template = rng.choice(COMPLAINT_TEMPLATES[cat])
                complaints.append({
                    "incident_id": rec["incident_id"],
                    "timestamp": rec["timestamp"],
                    "category": cat,
                    "student_complaint_redacted": template.format(q=rng.randint(1, 40)),
                    "sentiment": "critical" if cat in ("database_bottleneck", "application_failure") else "warning"
                })
            idx += 1
            
    # Noisy / Overlapping Phase (600 records)
    for rep in range(100):
        for cat in CATEGORIES:
            ts = start_time + timedelta(minutes=idx)
            rec = generate_record(rng, idx, cat, ts, noisy=True)
            records.append(rec)
            if cat != "normal" and rng.random() < 0.35:
                template = rng.choice(COMPLAINT_TEMPLATES[cat])
                complaints.append({
                    "incident_id": rec["incident_id"],
                    "timestamp": rec["timestamp"],
                    "category": cat,
                    "student_complaint_redacted": template.format(q=rng.randint(1, 40)),
                    "sentiment": "critical" if rec["is_ambiguous"] else "warning"
                })
            idx += 1

    # Write CSV
    out_csv = SYNTHETIC_DIR / "realistic_exam_incidents.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(records)

    print(f"Generated {len(records)} realistic incident records at: {out_csv}")
    
    # Also write complaints JSON
    out_complaints = SYNTHETIC_DIR / "student_complaints.json"
    with open(out_complaints, "w", encoding="utf-8") as f:
        json.dump(complaints, f, indent=2)
    print(f"Generated {len(complaints)} student complaints at: {out_complaints}")

    # Generate Apache log file
    apache_log_path = RAW_DIR / "sample_apache_access.log"
    generate_apache_logs(records, apache_log_path)
    
    return out_csv, out_complaints, apache_log_path

if __name__ == "__main__":
    generate_all_datasets()
