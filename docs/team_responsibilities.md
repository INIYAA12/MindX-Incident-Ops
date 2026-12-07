# Team Responsibilities & Workstream Allocations

**System:** AI-Powered Exam Portal Slowdown Root-Cause Analysis System (MindX)  
**Hackathon:** TCS AI Hackathon 2025

---

### Member 1 — Machine Learning Engineer
* **Core Responsibilities:**
  * Feature engineering and dataset preprocessing (`backend/app/ml/preprocessor.py`).
  * Engineered domain ratios (`db_ratio`, `load_factor`, `error_ratio`, `latency_ratio`) using leak-free standard scaling.
  * Statistical threshold anomaly detector and unsupervised Isolation Forest model (`backend/app/ml/anomaly.py`).
  * Random Forest multi-class classifier with probability calibration and confidence estimation (`backend/app/ml/classifier.py`).
  * Telemetry evidence scoring and alternative hypothesis ranking (`backend/app/ml/evidence.py`).
  * Leak-free model training and serialization pipeline (`scripts/train_models.py`, `models/`).
  * Baseline comparison (Random Forest vs Majority class) and evaluation reporting (`scripts/evaluate_models.py`).
  * Automated ML unit tests (`tests/test_ml.py`).

---

### Member 2 — Data Engineer
* **Core Responsibilities:**
  * Synthetic incident dataset generation (`data/synthetic/realistic_exam_incidents.csv`).
  * Ingestion of realistic noise, overlapping metric ranges, and ambiguous failure cases (`scripts/generate_synthetic_data.py`).
  * Generation and redaction of simulated student exam complaints (`data/synthetic/student_complaints.json`).
  * Apache Combined Log Format generation and parser engine (`scripts/ingest_apache_logs.py`, `data/raw/sample_apache_access.log`).
  * Data schema validation, cleaning, deduplication, and missing-value imputation.
  * Preservation of clean boundaries: ensuring Apache logs reflect ingress HTTP metrics without conflating host CPU/memory/DB metrics.
  * Comprehensive dataset provenance and limitation documentation (`docs/dataset_provenance.md`).

---

### Member 3 — Backend Engineer
* **Core Responsibilities:**
  * High-performance FastAPI application architecture (`backend/app/main.py`).
  * REST API routing for dashboard, incidents, alerts, reports, metrics, logs, and dataset uploads (`backend/app/api/`).
  * Local development SQLite database with parameterization and cloud Supabase/PostgreSQL schema readiness (`backend/app/database/db.py`).
  * Pydantic request and response validation schemas (`backend/app/schemas/`).
  * Automatic demo data seeding on application startup.
  * File upload safeguards: 10MB limits, CSV validation, error handling (`backend/app/api/datasets.py`).
  * Comprehensive API integration testing suite (`backend/tests/test_api.py`).

---

### Member 4 — Frontend Engineer
* **Core Responsibilities:**
  * Professional operations dashboard built with React 18, Vite, TypeScript, and Tailwind CSS (`frontend/`).
  * Dark navy (`#0b0f19`) and slate visual aesthetic with cyan/blue accents and accessible typography.
  * Evaluator demo entry and role-selection screen (`frontend/src/components/LoginView.tsx`).
  * Overview dashboard featuring KPI telemetry cards, SVG trend charts, and root-cause breakdown (`frontend/src/components/OverviewView.tsx`).
  * Searchable, filterable incident explorer table (`frontend/src/components/IncidentsView.tsx`).
  * Root-cause diagnosis deep dive with evidence cards, metric gauges, and remediation roadmap (`frontend/src/components/IncidentDetailView.tsx`).
  * Apache server access log explorer with status code filtering and IP/URI search (`frontend/src/components/MetricsLogsView.tsx`).
  * Real-time Alert Center with acknowledge and resolve lifecycle buttons (`frontend/src/components/AlertsView.tsx`).
  * Dataset upload drag-and-drop zone with schema compatibility reporting (`frontend/src/components/DatasetUploadView.tsx`).
  * AI incident report viewer with timeline milestones and print/export support (`frontend/src/components/ReportsView.tsx`).
  * Live telemetry simulator modal supporting preset failure scenarios (`frontend/src/components/AnalyzeModal.tsx`).

---

### Member 5 — AI Integration and Incident Intelligence Engineer
* **Core Responsibilities:**
  * Incident intelligence and explanation synthesis layer (`backend/app/services/ai_intelligence.py`).
  * Dual-mode architecture:
    1. **Deterministic Rule-Grounded Engine:** Zero paid API keys required; produces structured executive summaries, technical diagnoses, and chronological milestone progressions.
    2. **Google Gemini 1.5 Flash Integration:** Active when `GEMINI_API_KEY` is provided, utilizing strict anti-hallucination telemetry prompts.
  * Direct correlation of student complaint tickets with server-side metrics (e.g. correlating 504 timeouts with DB latency spikes).
  * Formulation of domain-specific remediation roadmaps (P0, P1, P2 engineering actions).
  * Evaluation of alternative hypotheses when metric signals exhibit multi-factor ambiguity.
