# Dataset Provenance, Schemas, and Limitations

**Workstream:** Member 2 — Data Engineering  
**System:** AI-Powered Exam Portal Slowdown Root-Cause Analysis System

---

## 1. Provenance Overview

To simulate real-world university online examination conditions, data ingestion in this system spans two primary streams:

1. **System & Application Monitoring Metrics (`data/synthetic/realistic_exam_incidents.csv`):**
   - **Provenance:** Synthetically generated using domain-informed probabilistic distributions (bounded Gaussian with controlled temporal autocorrelation).
   - **Scope:** 1,800 records across 6 distinct operating states (200 baseline clean records + 100 realistic noisy/overlapping records per category).
   - **Purpose:** Training and benchmarking anomaly detection and root-cause classification models without exposing confidential campus data.
   - **Label Transparency:** Labels are strictly simulated ground truth. Real-world systems exhibit non-deterministic multi-factor degradation that cannot be captured by synthetic labels alone.

2. **Web Server Access Logs (`data/raw/sample_apache_access.log`):**
   - **Provenance:** Apache Combined Log Format records generated to mirror real exam portal request traffic patterns (based on standards from public repositories like [Loghub](https://github.com/logpai/loghub)).
   - **Strict Data Engineering Principle:** Apache logs contain only HTTP request details (IP, timestamp, HTTP verb, URI, status code, response byte size, user agent, response duration). They **do NOT** contain internal host metrics (CPU %, memory %, DB pool saturation). The system explicitly keeps these boundaries distinct.

3. **Student Complaint Incident Reports (`data/synthetic/student_complaints.json`):**
   - **Provenance:** Simulated student and proctor feedback during portal slowdowns.
   - **Privacy Protection:** All Personally Identifiable Information (PII) such as student IDs, names, and IP addresses are scrubbed or replaced with synthetic pseudonyms prior to analysis.

---

## 2. Data Schemas

### A. Monitoring Metric Records
| Field | Type | Description | Valid Range |
|---|---|---|---|
| `incident_id` | String | Unique tracking identifier (e.g. `INC-2025-0042`) | Alphanumeric |
| `timestamp` | ISO-8601 | Normalized UTC/IST timestamp | Valid datetime |
| `active_users` | Integer | Concurrent exam takers on the portal | 10 – 2,000 |
| `response_time_ms` | Float | End-to-end request latency in milliseconds | 20 – 5,000 ms |
| `cpu_usage_pct` | Float | Host cluster CPU utilization percentage | 0.0 – 100.0 % |
| `memory_usage_pct` | Float | Host cluster RAM utilization percentage | 0.0 – 100.0 % |
| `db_query_time_ms` | Float | Average execution time for SQL queries | 5 – 4,000 ms |
| `network_latency_ms`| Float | Round-trip network ping to client nodes | 1 – 2,000 ms |
| `bandwidth_usage_pct`| Float | Gateway bandwidth consumption | 0.0 – 100.0 % |
| `error_count` | Integer | HTTP 5xx / 4xx error occurrences in window | 0 – 500 |
| `root_cause` | String | Target category (Normal or 5 failure types) | Nominal (6 classes) |
| `noise_level` | String | `clean` or `noisy` | Nominal |
| `is_ambiguous` | Boolean | True if metrics exhibit cross-category overlap | True / False |

### B. Apache Server Access Logs
| Field | Type | Example |
|---|---|---|
| `client_ip` | String | `10.24.112.5` |
| `timestamp_iso` | ISO-8601 | `2025-02-10T09:05:00` |
| `http_method` | String | `POST` or `GET` |
| `endpoint` | String | `/api/v1/exam/submit` |
| `status_code` | Integer | `200`, `500`, `504` |
| `bytes_transferred` | Integer | `1420` |
| `response_time_ms`| Integer | `1250` |

---

## 3. Incident Categories

1. **`normal`:** Routine exam conditions, healthy cluster metrics, response times < 300ms, 0–2 transient errors.
2. **`cpu_overload`:** Server CPU pinned at 80–99%, high active concurrency, increased thread contention.
3. **`memory_pressure`:** Memory consumption > 85%, potential memory leak or GC pauses, tab lag.
4. **`database_bottleneck`:** Elevated DB query time (> 500ms up to 2,500ms), lock waits, connection exhaustion.
5. **`network_congestion`:** High round-trip latency (> 250ms), elevated gateway bandwidth (> 80%), packet retransmissions.
6. **`application_failure`:** Spike in 5xx internal server errors (25 to 100+), unhandled exceptions, auth crashes, even when CPU/DB metrics appear moderate.

---

## 4. Limitations & Real-World Caveats

1. **Synthetic Data Disclaimer:** Synthetic datasets allow verification of algorithm mechanics, feature pipelines, and UI integration, but high synthetic F1-score does **not** prove identical accuracy under chaotic production network environments.
2. **Correlation vs. Causation:** High CPU usage during an incident may be an effect rather than the primary cause (e.g., an unindexed database query causing cascading thread spinning). The system highlights supporting evidence and lists plausible alternative causes rather than asserting absolute certainty.
3. **Log Resolution:** Server logs reflect ingress traffic; they do not expose internal kernel or database locks without APM telemetry.
