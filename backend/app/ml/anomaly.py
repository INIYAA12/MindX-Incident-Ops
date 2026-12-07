"""Dual-mode Anomaly Detection: Statistical Thresholds + Isolation Forest.

Responsibility: Member 1 - Machine Learning Engineer
Features:
- Statistical rule-based threshold evaluation for explainability.
- Unsupervised Isolation Forest for multivariate anomaly detection.
- Hybrid confidence scoring combining statistical deviations and ML scores.
"""

from typing import Dict, Any, List, Tuple
import numpy as np
from sklearn.ensemble import IsolationForest

DEFAULT_THRESHOLDS = {
    "cpu_usage_pct": 85.0,
    "memory_usage_pct": 85.0,
    "response_time_ms": 500.0,
    "db_query_time_ms": 400.0,
    "network_latency_ms": 150.0,
    "bandwidth_usage_pct": 85.0,
    "error_count": 8,
}

class StatisticalAnomalyDetector:
    def __init__(self, thresholds: Dict[str, float] | None = None):
        self.thresholds = thresholds or DEFAULT_THRESHOLDS

    def evaluate(self, metrics: Dict[str, Any]) -> Tuple[bool, List[Dict[str, Any]]]:
        violations = []
        for metric, threshold in self.thresholds.items():
            val = float(metrics.get(metric, 0.0))
            if val >= threshold:
                violations.append({
                    "metric": metric,
                    "observed_value": val,
                    "threshold": threshold,
                    "difference": round(val - threshold, 2),
                    "severity": "critical" if val >= threshold * 1.25 else "warning",
                    "explanation": f"{metric.replace('_', ' ').title()} is elevated at {val} (threshold: {threshold})"
                })
        is_anomalous = len(violations) > 0
        return is_anomalous, violations

class IsolationForestAnomalyDetector:
    def __init__(self, contamination: float = 0.15, random_state: int = 42):
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=120,
            n_jobs=1
        )
        self.is_fitted = False

    def fit(self, X: np.ndarray) -> "IsolationForestAnomalyDetector":
        self.model.fit(X)
        self.is_fitted = True
        return self

    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        if not self.is_fitted:
            raise RuntimeError("IsolationForest model is not fitted.")
        raw_pred = self.model.predict(X)  # -1 for anomaly, 1 for normal
        is_anomaly = raw_pred == -1
        # Decision function: lower values mean more anomalous.
        # We invert and normalize roughly to a [0, 1] anomaly score.
        scores = self.model.decision_function(X)
        norm_scores = 1.0 / (1.0 + np.exp(scores * 5.0))
        return is_anomaly, norm_scores

class HybridAnomalyDetector:
    def __init__(self, thresholds: Dict[str, float] | None = None):
        self.stat_detector = StatisticalAnomalyDetector(thresholds)
        self.iforest_detector = IsolationForestAnomalyDetector()

    def fit_ml(self, X: np.ndarray):
        self.iforest_detector.fit(X)

    def analyze(self, metrics: Dict[str, Any], X_scaled: np.ndarray) -> Dict[str, Any]:
        stat_anomaly, violations = self.stat_detector.evaluate(metrics)
        
        ml_anomaly = False
        anomaly_score = 0.0
        if self.iforest_detector.is_fitted:
            is_anom, scores = self.iforest_detector.predict(X_scaled)
            ml_anomaly = bool(is_anom[0])
            anomaly_score = round(float(scores[0]), 3)
        else:
            anomaly_score = round(min(1.0, len(violations) * 0.35), 3)

        combined_anomaly = stat_anomaly or (ml_anomaly and anomaly_score > 0.6)
        
        # Determine aggregate severity
        if any(v["severity"] == "critical" for v in violations) or anomaly_score > 0.8:
            severity = "critical"
        elif combined_anomaly:
            severity = "warning"
        else:
            severity = "healthy"

        return {
            "anomaly_detected": combined_anomaly,
            "statistical_anomaly": stat_anomaly,
            "ml_anomaly": ml_anomaly,
            "anomaly_score": anomaly_score,
            "severity": severity,
            "threshold_violations": violations,
        }
