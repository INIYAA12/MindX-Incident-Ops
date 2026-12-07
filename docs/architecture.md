# MindX Architecture: AI-Powered Exam Portal Root-Cause Analysis System

---

## 1. High-Level Architectural Diagram

```
+-----------------------------------------------------------------------------------------+
|                                    CLIENT APPLICATION                                    |
|   React 18 + TypeScript + Tailwind CSS Dashboard (Vite on http://localhost:5173)         |
|   - Login Screen & Demo Evaluator Entry (/api/auth/login, /api/auth/demo-login)             |
|   - Real-time Overview Dashboard & Incident Trends (Custom SVG Charts)                    |
|   - Incident Explorer & Filterable Telemetry Table                                      |
|   - Root-Cause Diagnosis View with Telemetry Evidence & Alternative Hypotheses           |
|   - Metrics & Apache HTTP Access Log Explorer                                            |
|   - Alert Center with Acknowledge/Resolve Actions                                       |
|   - Dataset Upload, Schema Validation & Ingestion                                       |
|   - AI-Grounded Incident Post-Mortem Report Generator & Vector PDF Export                |
|   - Live Telemetry Simulator Modal (Navbar -> Simulate Telemetry)                        |
+--------------------------------------------+--------------------------------------------+
                                             | HTTP / REST (JSON + Bearer Auth)
                                             v
+-----------------------------------------------------------------------------------------+
|                               FASTAPI BACKEND SERVICE                                   |
|   (Uvicorn on http://127.0.0.1:8000 | OpenAPI Docs at http://127.0.0.1:8000/docs)       |
|                                                                                         |
|   +-----------------------+   +------------------------+   +------------------------+   |
|   |   API Routers         |   |   Services             |   |   Persistence Layer    |   |
|   |   - /api/auth         |   |   - AnalysisEngine     |   |   - SQLite local dev   |   |
|   |   - /api/health       |   |   - AI Intelligence    |   |     (isolated tmp DB   |   |
|   |   - /api/dashboard    |   |   - PDF Generator      |   |      for pytest runs)  |   |
|   |   - /api/incidents    |   |   - Preprocessor       |   |   - Incidents Table    |   |
|   |   - /api/alerts       |   +------------------------+   |   - Alerts Table       |   |
|   |   - /api/reports      |                                |   - Reports Table      |   |
|   |   - /api/metrics      |                                |   - Metrics Table      |   |
|   |   - /api/datasets     |                                +------------------------+   |
|   +-----------------------+                                                             |
+--------------------------------------------+--------------------------------------------+
                                             | Model Artifacts
                                             v
+-----------------------------------------------------------------------------------------+
|                         MACHINE LEARNING & EVIDENCE PIPELINE                            |
|                                                                                         |
|   [Raw Telemetry Metrics]                                                               |
|             |                                                                           |
|             v                                                                           |
|   [Domain Feature Engineering]                                                          |
|   (db_ratio, load_factor, error_ratio, latency_ratio via StandardScaler)                |
|             |                                                                           |
|             +---------------------------------------+                                   |
|             |                                       |                                   |
|             v                                       v                                   |
|   [Hybrid Anomaly Detection]             [Random Forest Classifier]                     |
|   - Statistical Threshold Violations     - 150 Estimators, max_depth=12                 |
|   - Unsupervised Isolation Forest        - 6 Classes, Probability Calibration           |
|             |                                       |                                   |
|             +-------------------+-------------------+                                   |
|                                 |                                                       |
|                                 v                                                       |
|                     [Evidence & Reasoning Engine]                                       |
|                     - Telemetry Evidence Itemization                                    |
|                     - Ambiguity Detection & Alternative Hypotheses                      |
|                     - Domain-Specific Remediation Roadmap                               |
|                     - AI Grounded Explanation (Deterministic or Gemini 1.5 Flash)       |
+-----------------------------------------------------------------------------------------+
```

---

## 2. Telemetry Processing Pipeline

```
Raw Metrics & Apache Logs
       │
       ▼
Data Ingestion & Cleaning (Missing-value imputation, PII scrubbed from student feedback)
       │
       ▼
Feature Engineering (Scaled ratios: db_ratio, load_factor, error_ratio, latency_ratio)
       │
       ├─────────────────────────────────┐
       ▼                                 ▼
Statistical Threshold Check       Isolation Forest Anomaly Detection
       │                                 │
       └────────────────┬────────────────┘
                        ▼
               Combined Anomaly Score
                        │
                        ▼
       Random Forest Classification (150 trees)
                        │
                        ├─────────────────────────────────┐
                        ▼                                 ▼
             Top Root-Cause Prediction        Probability Overlap Check
                        │                     (Alternative Hypotheses if Δ < 0.18)
                        ▼                                 │
             Telemetry Evidence Scoring                   │
                        │                                 │
                        └────────────────┬────────────────┘
                                         ▼
                     Incident Result & Grounded AI Report
```

---

## 3. Data Flow & Security Guardrails

1. **Zero Hallucination Constraint:** The root cause and metrics are computed deterministically by Scikit-learn and threshold evaluators before touching any explanation layer. The AI layer is strictly constrained to summarize and explain the verified facts.
2. **Authentication & RBAC:** Protected API routes require HMAC-SHA256 signed Bearer tokens issued via `/api/auth/login` or `/api/auth/demo-login`, with PBKDF2-SHA256 salted password verification, token revocation on `/api/auth/logout`, and role guards (`Lead SRE`, `Exam Ops Coordinator`, `System Evaluator`).
3. **Student Privacy Protection:** All synthetic student complaints and proctor notes use redacted/anonymized templates prior to analysis.
4. **Upload Size & Path Safeguards:** Custom CSV uploads are limited to 10MB with strict filename sanitization against path traversal, `.csv` extension verification, UTF-8 decoding, and numeric range checks.
5. **Parameterized Database & Restricted CORS:** All SQLite queries use parameterized statements, and CORS restricts origins to configured frontend URLs.
