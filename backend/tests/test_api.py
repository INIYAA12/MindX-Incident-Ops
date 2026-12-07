"""Backend API Integration Tests.

Responsibility: Member 3 - Backend Engineer
Tests all major REST endpoints, schema validation, and analysis workflows
using an isolated temporary SQLite database.
"""

import sys
import tempfile
import unittest
from pathlib import Path
from starlette.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.database import db
from backend.app.main import app


class TestBackendAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.TemporaryDirectory()
        cls._orig_db_path = db.DB_PATH
        db.configure_db(Path(cls._tmpdir.name) / "test_api.db")
        cls.client = TestClient(app)
        cls.client.__enter__()
        login_resp = cls.client.post("/api/auth/demo-login")
        assert login_resp.status_code == 200
        cls.headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)
        db.configure_db(cls._orig_db_path)
        cls._tmpdir.cleanup()

    def test_health_check(self):
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["status"], "healthy")
        self.assertTrue(data["ml_engine_loaded"])

    def test_dashboard_summary(self):
        resp = self.client.get("/api/dashboard/summary", headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("total_monitored_incidents", data)
        self.assertIn("root_cause_distribution", data)
        self.assertIn("recent_trend", data)
        self.assertEqual(
            sum(data["root_cause_distribution"].values()),
            data["total_monitored_incidents"],
        )

    def test_incidents_list(self):
        resp = self.client.get("/api/incidents?limit=10", headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("items", data)
        self.assertGreater(data["total"], 0)

    def test_incident_analyze_endpoint(self):
        payload = {
            "incident_id": "TEST-INC-DB-001",
            "timestamp": "2025-02-10T11:00:00",
            "metrics": {
                "active_users": 250,
                "response_time_ms": 1400.0,
                "cpu_usage_pct": 50.0,
                "memory_usage_pct": 60.0,
                "db_query_time_ms": 1600.0,
                "network_latency_ms": 30.0,
                "bandwidth_usage_pct": 40.0,
                "error_count": 2,
                "student_complaint": "Question 4 failed to save. Timeout 504."
            }
        }
        resp = self.client.post("/api/incidents/analyze", json=payload, headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["incident_id"], "TEST-INC-DB-001")
        self.assertEqual(data["predicted_root_cause"], "database_bottleneck")
        self.assertTrue(data["anomaly_detected"])
        self.assertGreater(len(data["evidence"]), 0)

    def test_alerts_endpoint(self):
        resp = self.client.get("/api/alerts", headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("items", data)

    def test_reports_endpoint(self):
        inc_resp = self.client.get("/api/incidents?limit=1", headers=self.headers)
        items = inc_resp.json()["items"]
        self.assertGreater(len(items), 0)
        inc_id = items[0]["incident_id"]
        rep_resp = self.client.get(f"/api/reports/{inc_id}", headers=self.headers)
        self.assertEqual(rep_resp.status_code, 200)
        rep_data = rep_resp.json()
        self.assertEqual(rep_data["incident_id"], inc_id)
        self.assertIn("executive_summary", rep_data)
        self.assertIn("timeline", rep_data)

    def test_metrics_and_logs(self):
        m_resp = self.client.get("/api/metrics?limit=10", headers=self.headers)
        self.assertEqual(m_resp.status_code, 200)

        l_resp = self.client.get("/api/logs?limit=10", headers=self.headers)
        self.assertEqual(l_resp.status_code, 200)

    def test_datasets_summary(self):
        resp = self.client.get("/api/datasets/summary", headers=self.headers)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("synthetic", data)


if __name__ == "__main__":
    unittest.main()
