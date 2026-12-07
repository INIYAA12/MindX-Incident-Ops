# MindX: Hackathon Demonstration Guide

**Project:** AI-Powered Exam Portal Slowdown Root-Cause Analysis System  
**Presentation Time:** 5 – 7 Minutes  
**Audience:** Hackathon Jury, Evaluators, Campus IT Leadership

---

## 1. Demo Preparation Checklist

1. **Verify Backend is running:**
   ```powershell
   & .\.venv\Scripts\python.exe -c "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/api/health').read().decode())"
   ```
   *Expected: `status: "healthy", ml_engine_loaded: true`*

2. **Verify Frontend is running:**
   *Open browser at:* `http://localhost:5173/`

---

## 2. Step-by-Step Presentation Script

### Step 1: The Landing Screen & Role Selector (30 Seconds)
* **Action:** Open `http://localhost:5173`. Show the dark navy, high-contrast entry screen.
* **Talking Point:**
  > "During high-stakes online examinations, universities face critical latency spikes, database locks, and session dropouts. IT administrators cannot afford to guess why a slowdown is happening. MindX is an intelligent, multi-workstream incident-analysis platform designed to ingest server logs, metrics, error spikes, and student tickets to deliver grounded root-cause diagnosis in seconds."
* **Action:** Click **"Sign in with Demo Account"** on the login screen to enter the operations center with preloaded historical telemetry.

---

### Step 2: Overview Dashboard & Real-Time KPIs (1 Minute)
* **Action:** Direct attention to the top KPI cards and trend graphs.
* **Highlight:**
  * **Cluster Status:** Displays current health (`CRITICAL DEGRADATION`, `MODERATE PRESSURE`, or `SYSTEM OPTIMAL`).
  * **Response Time & DB Query Latency Trends:** Polyline chart illustrating latency spikes over time.
  * **Root-Cause Distribution:** Visual breakdown of failure categories classified by the Random Forest model (Database Bottleneck, CPU Overload, Memory Pressure, Network Congestion, Application Failure).
  * **Recent Critical Incidents Quick Table:** Live feed showing detected anomalies.

---

### Step 3: Incident Explorer & Filtering (1 Minute)
* **Action:** Click **"Incident Explorer"** on the left navigation sidebar.
* **Demonstration:**
  * Use the **Severity filter** to toggle between `Critical`, `Warning`, and `Healthy`.
  * Use the **Root Cause filter** to isolate `database_bottleneck` or `cpu_overload`.
  * Type `question` or `timeout` into the live search bar to show real-time filtering across student complaints.
  * Point out the **Confidence %** column (calibrated probability output, not an LLM guess).
  * Click **"Diagnosis"** on a critical database or CPU incident.

---

### Step 4: Root-Cause Diagnosis & Telemetry Evidence (1.5 Minutes)
* **Action:** Show the **Root-Cause Diagnosis** deep dive view.
* **Key Differentiator to Emphasize:**
  > "Notice that our system does NOT hallucinate or blindly accept an LLM prompt. The diagnosis is derived from Scikit-Learn Random Forest classification and hybrid threshold evaluation, directly grounded in actual telemetry."
* **Walkthrough:**
  1. **Primary Diagnosed Root Cause:** Clearly displays the failure type with confidence rating.
  2. **Telemetry Evidence Cards:** Explicitly itemizes which metrics violated thresholds (e.g. `db_query_time_ms: 1650ms (Threshold: 400ms)`).
  3. **Observed Cluster Telemetry Gauges:** Visual comparison of CPU, Memory, DB Latency, and Network Saturation against baseline SLA lines.
  4. **Student Ticket Correlation:** Highlights student feedback (e.g., *"504 Gateway Timeout while submitting question 15"*) with PII safely redacted.
  5. **Alternative Plausible Hypotheses:** Explains secondary causes when overlapping metrics create ambiguity (uncertainty handling).
  6. **Remediation Roadmap:** Prescribes prioritized P0, P1, and P2 engineering interventions.

---

### Step 5: AI Post-Mortem Incident Report (1 Minute)
* **Action:** Click **"Open AI Incident Post-Mortem"** (or open **AI Incident Reports** from sidebar).
* **Demonstration:**
  * View the generated 10-section post-mortem document and correlated Apache access logs.
  * Highlight that the complete report was generated using the **Deterministic Grounded Engine**—confirming the entire platform runs 100% offline with zero paid API keys!
  * Mention that if a `GEMINI_API_KEY` is provided in `.env`, the system uses the configured Gemini model with strict telemetry grounding.
  * Click **"Download PDF"** (or **"Print Report"**) to export a vector ReportLab post-mortem for university leadership.

---

### Step 6: Interactive Live Telemetry Simulator (1 Minute)
* **Action:** Click the top navbar button: **"Simulate Telemetry"** (or use the **Diagnostic Test Bench** presets in Root-Cause Diagnosis).
* **Demonstration:**
  * Show the interactive modal.
  * Click the preset **"Database Bottleneck"** (DB=1650ms, Response=1450ms). Click **"Execute ML Inference"**.
    * *Result:* Instant diagnosis as `database_bottleneck`.
  * Click the preset **"500 Crash Surge"** (Errors=55, Response=1400ms). Click **"Execute ML Inference"**.
    * *Result:* Instant diagnosis as `application_failure`.
  * Click the preset **"Normal Operation"** (CPU=34%, DB=75ms, Errors=0). Click **"Execute ML Inference"**.
    * *Result:* Instant diagnosis as `normal` with 99% confidence and zero anomaly alerts.

---

### Step 7: Alert Management & Apache Log Explorer (30 Seconds)
* **Action:** Quick tour of:
  * **Alert Center:** Click "Acknowledge" or "Resolve" on an active alert to show instant status transitions.
  * **Metrics & Apache Logs:** Review the Apache Combined Log stream, demonstrating that ingress HTTP access logs are properly ingested without conflating internal host metrics.
  * **OpenAPI & ML Metadata:** Show `/docs` and `GET /api/ml/metadata` for model accuracy metrics (+83.3% over majority baseline on synthetic holdout data) and feature importances.

---

## 3. Concluding Summary
> "MindX brings enterprise site reliability engineering into the academic sphere. It protects students from unfair examination disruptions through automated detection, transparent telemetry evidence, and actionable remediation roadmaps."
