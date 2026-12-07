"""Central Root-Cause Analysis and Inference Engine.

Integrates:
- Member 1 (ML Preprocessor, Anomaly Detector, Classifier, Evidence)
- Member 2 (Data Validation and Normalization)
- Member 3 (Persistence and Alerting)
- Member 5 (AI Grounded Explanation)
"""

from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import uuid
import joblib

from backend.app.core.config import settings, PROJECT_ROOT
from backend.app.ml.preprocessor import MLDataPreprocessor
from backend.app.ml.anomaly import HybridAnomalyDetector
from backend.app.ml.classifier import RootCauseClassifier
from backend.app.ml.evidence import extract_evidence, get_recommended_actions
from backend.app.database import db

MODELS_DIR = PROJECT_ROOT / "models"

class IncidentAnalysisEngine:
    def __init__(self):
        self.preprocessor: Optional[MLDataPreprocessor] = None
        self.anomaly_detector: Optional[HybridAnomalyDetector] = None
        self.classifier: Optional[RootCauseClassifier] = None
        self.is_loaded = False

    def load_models(self):
        prep_path = MODELS_DIR / "preprocessor.joblib"
        iforest_path = MODELS_DIR / "isolation_forest.joblib"
        clf_path = MODELS_DIR / "root_cause_classifier.joblib"

        if not (prep_path.exists() and clf_path.exists()):
            raise FileNotFoundError(
                f"Trained models not found in {MODELS_DIR}. "
                "Run `python scripts/train_models.py` before launching the analysis engine."
            )

        self.preprocessor = joblib.load(prep_path)
        iforest = joblib.load(iforest_path) if iforest_path.exists() else None
        self.classifier = RootCauseClassifier.load(clf_path)

        # Initialize hybrid anomaly detector with custom config thresholds
        thresholds = {
            "cpu_usage_pct": settings.CPU_THRESHOLD_PCT,
            "memory_usage_pct": settings.MEMORY_THRESHOLD_PCT,
            "response_time_ms": settings.RESPONSE_TIME_THRESHOLD_MS,
            "db_query_time_ms": settings.DB_QUERY_TIME_THRESHOLD_MS,
            "network_latency_ms": settings.NETWORK_LATENCY_THRESHOLD_MS,
            "error_count": settings.ERROR_COUNT_THRESHOLD,
        }
        self.anomaly_detector = HybridAnomalyDetector(thresholds)
        if iforest:
            if hasattr(iforest, "model") and hasattr(iforest.model, "n_jobs"):
                iforest.model.n_jobs = 1
            self.anomaly_detector.iforest_detector = iforest

        self.is_loaded = True
        print("[AnalysisEngine] All ML models and threshold detectors loaded successfully.")

    def analyze_incident(
        self,
        metrics: Dict[str, Any],
        incident_id: Optional[str] = None,
        timestamp: Optional[str] = None,
        student_complaint: Optional[str] = None,
        provenance: str = "synthetic"
    ) -> Dict[str, Any]:
        """Perform end-to-end incident analysis."""
        if not self.is_loaded:
            self.load_models()

        now_str = timestamp or datetime.now().isoformat()
        inc_id = incident_id or f"INC-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6].upper()}"

        # 1. Feature Engineering & Scaling
        X_scaled = self.preprocessor.transform_single(metrics)

        # 2. Hybrid Anomaly Detection
        anom_res = self.anomaly_detector.analyze(metrics, X_scaled)

        # 3. Root Cause Classification
        clf_res = self.classifier.predict_with_confidence(X_scaled)

        predicted_cause = clf_res["predicted_root_cause"]
        confidence = clf_res["confidence"]
        is_uncertain = clf_res["is_uncertain"]

        # If no anomaly was detected at all, ensure root cause is normal
        if not anom_res["anomaly_detected"]:
            predicted_cause = "normal"
            confidence = 0.99
            is_uncertain = False

        # 4. Telemetry Evidence Extraction
        evidence_items = extract_evidence(metrics, predicted_cause)
        recommended_actions = get_recommended_actions(predicted_cause)

        # Format structured output
        result = {
            "incident_id": inc_id,
            "timestamp": now_str,
            "anomaly_detected": anom_res["anomaly_detected"],
            "anomaly_score": anom_res["anomaly_score"],
            "severity": anom_res["severity"],
            "status": "investigating" if anom_res["anomaly_detected"] else "resolved",
            "predicted_root_cause": predicted_cause,
            "confidence": confidence,
            "is_uncertain": is_uncertain,
            "metrics": metrics,
            "evidence": evidence_items,
            "alternative_causes": clf_res.get("alternative_causes", []),
            "recommended_actions": recommended_actions,
            "student_complaint": student_complaint,
            "analysis_source": "ml_plus_rules",
            "data_provenance": provenance,
        }

        # 5. Persist to DB
        db.save_incident(result)

        # 6. Create Alert if Critical or Warning
        if anom_res["severity"] in ("critical", "warning"):
            alert_id = f"ALT-{inc_id}"
            db.save_alert({
                "alert_id": alert_id,
                "incident_id": inc_id,
                "timestamp": now_str,
                "severity": anom_res["severity"],
                "title": f"Exam Slowdown: {predicted_cause.replace('_', ' ').title()}",
                "message": (
                    f"Anomaly score {anom_res['anomaly_score']}. "
                    f"Evidence: {evidence_items[0]['explanation'] if evidence_items else 'Elevated metrics detected.'}"
                ),
                "status": "active",
                "metric_trigger": evidence_items[0]["metric"] if evidence_items else "response_time_ms"
            })

        return result

analysis_engine = IncidentAnalysisEngine()
