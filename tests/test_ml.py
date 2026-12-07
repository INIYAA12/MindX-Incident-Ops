"""Unit Tests for Machine Learning & Evidence Pipelines.

Supports both standard library `unittest` and `pytest`.
Responsibility: Member 1 - Machine Learning Engineer
"""

import sys
import unittest
from pathlib import Path
import numpy as np
import joblib

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.ml.preprocessor import MLDataPreprocessor
from backend.app.ml.anomaly import StatisticalAnomalyDetector
from backend.app.ml.classifier import RootCauseClassifier
from backend.app.ml.evidence import extract_evidence, get_recommended_actions

MODELS_DIR = PROJECT_ROOT / "models"

class TestMLPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prep = joblib.load(MODELS_DIR / "preprocessor.joblib")
        cls.iforest = joblib.load(MODELS_DIR / "isolation_forest.joblib")
        cls.clf = RootCauseClassifier.load(MODELS_DIR / "root_cause_classifier.joblib")

    def test_preprocessor_transformation(self):
        raw_record = {
            "active_users": 100,
            "response_time_ms": 200.0,
            "cpu_usage_pct": 45.0,
            "memory_usage_pct": 50.0,
            "db_query_time_ms": 80.0,
            "network_latency_ms": 20.0,
            "bandwidth_usage_pct": 35.0,
            "error_count": 0,
        }
        scaled = self.prep.transform_single(raw_record)
        self.assertEqual(scaled.shape, (1, len(self.prep.feature_names)))
        self.assertFalse(np.isnan(scaled).any())

    def test_statistical_anomaly_detector(self):
        detector = StatisticalAnomalyDetector()
        normal_record = {
            "cpu_usage_pct": 40.0,
            "memory_usage_pct": 50.0,
            "response_time_ms": 150.0,
            "db_query_time_ms": 70.0,
            "network_latency_ms": 25.0,
            "bandwidth_usage_pct": 30.0,
            "error_count": 0,
        }
        is_anom, violations = detector.evaluate(normal_record)
        self.assertFalse(is_anom)
        self.assertEqual(len(violations), 0)

        spike_record = dict(normal_record)
        spike_record["db_query_time_ms"] = 1200.0
        is_anom, violations = detector.evaluate(spike_record)
        self.assertTrue(is_anom)
        self.assertTrue(any(v["metric"] == "db_query_time_ms" for v in violations))

    def test_database_bottleneck_prediction(self):
        db_incident = {
            "active_users": 200,
            "response_time_ms": 1200.0,
            "cpu_usage_pct": 45.0,
            "memory_usage_pct": 60.0,
            "db_query_time_ms": 1500.0,
            "network_latency_ms": 30.0,
            "bandwidth_usage_pct": 40.0,
            "error_count": 2,
        }
        X = self.prep.transform_single(db_incident)
        result = self.clf.predict_with_confidence(X)
        self.assertEqual(result["predicted_root_cause"], "database_bottleneck")
        self.assertGreater(result["confidence"], 0.50)
        self.assertIn("probability_distribution", result)

    def test_cpu_overload_prediction(self):
        cpu_incident = {
            "active_users": 500,
            "response_time_ms": 1100.0,
            "cpu_usage_pct": 96.0,
            "memory_usage_pct": 55.0,
            "db_query_time_ms": 90.0,
            "network_latency_ms": 25.0,
            "bandwidth_usage_pct": 40.0,
            "error_count": 5,
        }
        X_cpu = self.prep.transform_single(cpu_incident)
        res_cpu = self.clf.predict_with_confidence(X_cpu)
        self.assertEqual(res_cpu["predicted_root_cause"], "cpu_overload")

    def test_evidence_extraction(self):
        db_metrics = {
            "db_query_time_ms": 1500.0,
            "response_time_ms": 1200.0,
            "cpu_usage_pct": 45.0,
        }
        evidence = extract_evidence(db_metrics, "database_bottleneck")
        self.assertGreaterEqual(len(evidence), 1)
        self.assertTrue(any(e["metric"] == "db_query_time_ms" for e in evidence))

        actions = get_recommended_actions("database_bottleneck")
        self.assertGreaterEqual(len(actions), 2)

    def test_missing_and_incomplete_metrics(self):
        incomplete_record = {
            "response_time_ms": 900.0,
            "cpu_usage_pct": 92.0,
        }
        scaled = self.prep.transform_single(incomplete_record)
        result = self.clf.predict_with_confidence(scaled)
        self.assertIn("predicted_root_cause", result)
        self.assertIn(result["predicted_root_cause"], self.clf.classes_)

if __name__ == "__main__":
    unittest.main()
