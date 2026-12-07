# MindX Incident Ops: AI-Powered Exam Portal Slowdown Root-Cause Analysis System

**Autonomous Incident Diagnosis & Operational SRE Platform for University Online Examination Portals**

---

## 1. Project Overview & Problem Statement

During high-stakes online examinations, universities and testing agencies routinely encounter severe operational slowdowns:
* Exam questions taking 10+ seconds to load or freezing halfway through sections.
* Database connection timeouts upon submitting answers (`504 Gateway Timeout`).
* Session drops, authentication errors, and browser tab memory crashes.
* Inundation of the student support desk with frantic complaints.

IT administrators and exam proctors face a critical dilemma: **What is the actual root cause?**
* Is the primary database deadlocked on a question bank query?
* Is host CPU computational capacity exhausted by proctoring stream encryption?
* Is it a memory leak in the node worker cluster?
* Is campus network gateway bandwidth congested on VLAN 104?
* Or is it code-level unhandled 500 exceptions in the student submission handler?

**MindX Incident Ops** is an end-to-end operational incident-analysis system that ingests Apache web server logs, system telemetry, error spikes, and student complaints to:
1. Detect anomalies using hybrid statistical thresholds and unsupervised Isolation Forest.
2. Classify root causes with calibrated confidence using Random Forest multi-class classification across 6 categories.
3. Itemize supporting empirical telemetry evidence (observed vs. baseline SLA) and correlated Apache access logs.
4. Evaluate alternative plausible causes when metrics exhibit ambiguous overlap.
5. Synthesize grounded post-mortem incident reports with numbered troubleshooting playbooks, executable diagnostic and remediation commands, verification criteria, and downloadable vector PDF export.

> **Core SRE Principle:** The system **never** blindly trusts an LLM guess. Every root-cause prediction is rooted strictly in empirical telemetry and verified classification models.

---

## 2. System Architecture & Technology Stack

```
[React 18 + TS + Tailwind CSS]  <--->  [FastAPI REST Backend]  <--->  [SQLite Persistence]
         (Port 5173)                          (Port 8000)             (backend/exam_root_cause.db)
                                                      |
                                                      v
                                      [Machine Learning Pipeline]
                                      - Scaled Feature Engineering (StandardScaler)
                                      - Isolation Forest Anomaly Detection (120 estimators)
                                      - Random Forest Classifier (150 trees)
                                      - Telemetry Evidence Scoring & Correlation
                                      - Evidence-Grounded SRE Playbook Engine
                                      - Native Vector PDF Engine (ReportLab)
                                      - Optional Google Gemini API Layer (GEMINI_API_KEY)
```

* **Frontend:** React 18, Vite, TypeScript (`strict: true`), Tailwind CSS, Lucide Icons, custom SVG telemetry trend charts.
* **Backend:** Python 3.12+, FastAPI, Uvicorn, Pydantic v2, Starlette, `python-dotenv`, ReportLab.
* **Security & Auth:** HMAC-SHA256 signed session tokens with expiry & logout revocation, PBKDF2-SHA256 salted password hashing, Role-Based Access Control (`Lead SRE`, `Exam Ops Coordinator`, `System Evaluator`), explicit CORS origins, and path-traversal-safe CSV upload validation.
* **Machine Learning:** Scikit-Learn (`RandomForestClassifier`, `IsolationForest`, `StandardScaler`, `DummyClassifier`), Pandas, NumPy, Joblib.
* **Data Engineering:** Apache Combined Log Format Ingestion Engine, Bounded-Gaussian Synthetic Telemetry Generator.
* **Database:** SQLite (`backend/exam_root_cause.db`) via parameterized `sqlite3` queries (isolated temporary DBs used during automated tests).
* **AI Intelligence:** Dual-mode engine — runs 100% offline using the deterministic evidence-grounded SRE playbook engine, with optional Google Gemini API enhancement when `GEMINI_API_KEY` is configured in `.env`.

### Data Provenance & Evaluation Transparency
* **Synthetic Benchmark Data:** `data/synthetic/realistic_exam_incidents.csv` (1,800 rows) and `data/synthetic/student_complaints.json` are synthetically generated for offline training and testing. Reported 100% test accuracy on the synthetic holdout split demonstrates pipeline separability rather than real-world production accuracy (see `docs/dataset_provenance.md`).
* **Simulated Telemetry:** The navbar **Simulate Telemetry** modal and **Diagnostic Test Bench** presets run real ML inference (`POST /api/incidents/analyze`) on user-supplied or preset inputs and tag records with `user_submitted_analysis` provenance.
* **Real Integrations:** FastAPI REST API, Scikit-Learn inference pipeline, Apache log parser, ReportLab vector PDF export, and optional Gemini API calls are live implementations.

---

## 3. Pre-Configured Safe Demo Credentials & RBAC

MindX includes local demo authentication (`DEMO_AUTH_ENABLED=true` in development) without requiring external OAuth providers:

| Role | Username / Email | Password | Access Scope |
|---|---|---|---|
| **Lead SRE** | `admin@mindx.local` (`sre_admin`) | `ExamOps@2025` | Full access: triage, incident/alert updates, telemetry simulation, CSV dataset uploads, PDF export |
| **Exam Ops Coordinator** | `coordinator@mindx.local` (`exam_coordinator`) | `Proctor#2025` | Alert acknowledge/resolve, incident status & checklist updates, telemetry simulation, PDF export |
| **System Evaluator** | `evaluator@mindx.local` (`system_evaluator`) | `DemoEvaluator@2025` | Read-only audit of dashboards/logs/reports, telemetry simulation, and PDF report export |

*Note: You can click **"Sign in with Demo Account"** on the login screen when `DEMO_AUTH_ENABLED=true` to authenticate via `POST /api/auth/demo-login` without embedding credentials in frontend code. For production deployments, set `ENVIRONMENT=production`, `DEMO_AUTH_ENABLED=false`, and a strong `AUTH_SECRET_KEY` in `.env`.*

---

## 4. Root-Cause Categories & Diagnostic Playbooks

MindX models and diagnoses 6 distinct operational categories:

1. **CPU Overload:** Host CPU capacity saturated (>85%), compute thread contention, proctor stream encryption bottlenecks.
2. **Memory Pressure:** Heap fragmentation (>85%), garbage collection pauses, swapping, worker process OOM risk.
3. **Database Bottleneck:** Query latency spike (>400ms), lock contention in `pg_stat_activity`, connection pool exhaustion.
4. **Network Congestion:** Transit latency (>150ms), packet drops, campus Wi-Fi AP contention, gateway saturation.
5. **Application Failure:** HTTP 5xx spikes, uncaught exception traces, broken downstream auth tokens.
6. **Normal Operation:** Nominal SLA baseline (<200ms latency, zero 5xx errors).

### Post-Mortem Report Structure (Phase 3 Standard)
Each generated report includes 10 required technical sections:
1. **Problem Identified:** Symptom summary and affected exam takers.
2. **Evidence:** Telemetry table and correlated Apache access logs (status code, endpoint, response time, client IP).
3. **Likely Root Cause:** Hypothesis connecting empirical data to root cause, with confidence score and alternative causes.
4. **Immediate Actions:** Prioritized P0 / P1 / P2 containment steps.
5. **Step-by-Step Resolution:** Numbered instructions, terminal commands, read-only diagnostic vs state-modifying flags, expected results, and risk ratings.
6. **Permanent Fix:** Long-term code, architecture, or indexing remedies.
7. **How to Verify the Fix:** Measurable criteria table with target SLA metrics.
8. **Prevention Strategy:** CI/CD safeguards, capacity reservation, monitoring rules.
9. **Expected Outcome:** Performance recovery expectation.
10. **Risk and Rollback Notes:** Blast radius, prerequisites, and rollback instructions.

---

## 5. Downloadable Vector PDF Reports (Phase 4)

MindX includes an integrated, local PDF export engine built with `ReportLab`:
* **Light, Ink-Friendly Theme:** White background with slate and cyan styling, independently styled from the dark web UI.
* **Vector Tables & Typography:** Clean page-breaking tables, code blocks for commands, and metadata headers.
* **Dynamic Page Numbering:** Automatic two-pass canvas rendering (`Page X of Y`).
* **Zero External Dependencies:** Runs 100% locally without cloud API keys or browser canvas clipping.
* Accessible via the **"Download PDF"** button in the AI Incident Reports view or directly via `GET /api/reports/{incident_id}/pdf`.

---

## 6. Local Setup and Execution (PowerShell)

### Prerequisites
* Windows 10/11 (or macOS / Linux)
* Python 3.12+
* Node.js v18+ & npm

### Optional Environment Configuration
```powershell
# Copy the template if you want to customize thresholds, CORS, or Gemini API key
Copy-Item .env.example .env
```
*No paid API key is required. When `GEMINI_API_KEY` is left empty, the offline deterministic playbook engine handles all post-mortem generation.*

### Terminal 1: Backend API (FastAPI)
```powershell
cd path\to\MindX-main

# Create & activate Python 3.12 virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
python -m pip install -r requirements.txt

# Start FastAPI backend server
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
* Backend URL: `http://127.0.0.1:8000`
* Swagger Interactive API Docs: `http://127.0.0.1:8000/docs`

### Terminal 2: Frontend Dashboard (Vite + React)
```powershell
cd path\to\MindX-main\frontend

# Install dependencies
npm install

# Start Vite development server
npm run dev
```
* Frontend URL: `http://localhost:5173`

---

## 7. Automated Testing Suite

MindX includes automated test suites covering ML algorithms, REST endpoints, security/RBAC regressions, and PDF generation (all API tests run against isolated temporary SQLite databases so your local app database is never modified):

```powershell
cd path\to\MindX-main
.\.venv\Scripts\Activate.ps1

# Run all automated backend & ML tests
python -m pytest tests/ backend/tests/ -v

# Verify strict TypeScript compilation & production frontend bundle
cd frontend
npm run build
```

### Test Coverage Highlights:
* `tests/test_ml.py`: Preprocessing, feature scaling, Isolation Forest anomaly scoring, Random Forest classification, evidence extraction.
* `backend/tests/test_api.py`: Health check, dashboard summary distribution consistency, incidents query, real-time ML analyze endpoint, alerts, reports, metrics/logs, and dataset summary.
* `backend/tests/test_enhanced.py`: All 6 root-cause categories verification, binary PDF generation (`%PDF-` header validation), authentication workflow, incident status/notes persistence, and checklist updates.
* `backend/tests/test_security_and_regressions.py`: Unauthenticated `401` checks, `/api/auth/me` token identity, logout revocation, RBAC `403` enforcement, CSV path traversal prevention, empty-cell imputation, batch ID uniqueness, CORS origin checks, and idempotent DB seeding.
