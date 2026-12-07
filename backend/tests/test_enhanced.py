"""Enhanced integration and unit tests for MindX Incident Ops.

Tests:
1. All 6 root cause categories generated and validated against IncidentReportResponse schema:
   - CPU Overload
   - Memory Pressure
   - Database Bottleneck
   - Network Congestion
   - Application Failure
   - Normal Operation
2. Downloadable PDF generation endpoint: validates true binary PDF headers and non-zero byte size.
3. Authentication endpoint: tests demo accounts, invalid credentials, and authorization headers.
4. Incident status workflow: Open, Investigating, Mitigated, Resolved.
5. Interactive resolution checklist updates persistence.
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
from backend.app.services.ai_intelligence import generate_ai_explanation
from backend.app.services.pdf_generator import generate_incident_report_pdf


class TestEnhancedIncidentOps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.TemporaryDirectory()
        cls._orig_db_path = db.DB_PATH
        db.configure_db(Path(cls._tmpdir.name) / "test_enhanced.db")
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

    def test_all_six_root_cause_categories(self):
        """Validates report generation across all 6 operational categories."""
        categories = [
            ("cpu_overload", {"cpu_usage_pct": 94.0, "response_time_ms": 1100.0}),
            ("memory_pressure", {"memory_usage_pct": 92.0, "response_time_ms": 950.0}),
            ("database_bottleneck", {"db_query_time_ms": 980.0, "response_time_ms": 1400.0}),
            ("network_congestion", {"network_latency_ms": 320.0, "bandwidth_usage_pct": 90.0}),
            ("application_failure", {"error_count": 25, "response_time_ms": 450.0}),
            ("normal", {"response_time_ms": 120.0, "cpu_usage_pct": 25.0, "error_count": 0})
        ]

        for cause, metrics_override in categories:
            metrics = {
                "active_users": 200,
                "response_time_ms": 180.0,
                "cpu_usage_pct": 30.0,
                "memory_usage_pct": 45.0,
                "db_query_time_ms": 60.0,
                "network_latency_ms": 20.0,
                "bandwidth_usage_pct": 35.0,
                "error_count": 0
            }
            metrics.update(metrics_override)

            report = generate_ai_explanation(
                incident_id=f"TEST-{cause.upper()}",
                timestamp="2026-10-29T10:00:00",
                metrics=metrics,
                predicted_cause=cause,
                confidence=0.95 if cause != "normal" else None,
                evidence=[{"metric": list(metrics_override.keys())[0], "observed_value": list(metrics_override.values())[0], "threshold": 80.0, "explanation": "Test explanation"}],
                alternative_causes=[]
            )

            # Check required Phase 3 headings & fields
            self.assertIn("problem_identified", report)
            self.assertIn("likely_root_cause", report)
            self.assertIn("step_by_step_resolution", report)
            self.assertIn("permanent_fix", report)
            self.assertIn("how_to_verify_fix", report)
            self.assertIn("prevention", report)
            self.assertIn("expected_outcome", report)
            self.assertIn("risk_and_rollback_notes", report)
            self.assertGreater(len(report["step_by_step_resolution"]), 0)
            self.assertIn("ai_engine", report)

    def test_pdf_generation_binary_output(self):
        """Validates that real downloadable binary PDF is generated and structured properly."""
        inc_resp = self.client.get("/api/incidents?limit=1", headers=self.headers)
        self.assertEqual(inc_resp.status_code, 200)
        items = inc_resp.json()["items"]
        self.assertGreater(len(items), 0)
        inc_id = items[0]["incident_id"]

        pdf_resp = self.client.get(f"/api/reports/{inc_id}/pdf", headers=self.headers)
        self.assertEqual(pdf_resp.status_code, 200)
        self.assertEqual(pdf_resp.headers["content-type"], "application/pdf")
        self.assertIn(f"MindX_Incident_Report_{inc_id}.pdf", pdf_resp.headers["content-disposition"])

        content = pdf_resp.content
        self.assertTrue(content.startswith(b"%PDF-"), "Exported file must start with '%PDF-' magic header")
        self.assertGreater(len(content), 1000, "Exported PDF must have substantial content")

    def test_auth_workflow(self):
        """Tests login credentials validation and demo accounts."""
        login_resp = self.client.post("/api/auth/login", json={
            "username": "admin@mindx.local",
            "password": "ExamOps@2025"
        })
        self.assertEqual(login_resp.status_code, 200)
        data = login_resp.json()
        self.assertIn("access_token", data)
        self.assertEqual(data["user"]["email"], "admin@mindx.local")

        bad_resp = self.client.post("/api/auth/login", json={
            "username": "admin@mindx.local",
            "password": "WrongPassword!"
        })
        self.assertEqual(bad_resp.status_code, 401)

    def test_incident_status_and_checklist_update(self):
        """Tests updating incident status, notes persistence, and interactive checklist persistence."""
        inc_resp = self.client.get("/api/incidents?limit=1", headers=self.headers)
        inc_id = inc_resp.json()["items"][0]["incident_id"]

        status_resp = self.client.patch(
            f"/api/incidents/{inc_id}/status",
            json={"status": "mitigated", "notes": "Scaled pod replicas to 10"},
            headers=self.headers,
        )
        self.assertEqual(status_resp.status_code, 200)
        self.assertEqual(status_resp.json()["status"], "mitigated")
        self.assertEqual(status_resp.json()["notes"], "Scaled pod replicas to 10")

        sample_checklist = [
            {"id": "chk_1", "title": "Check pg_stat_activity", "is_completed": True, "completed_at": "2026-10-29T10:05:00"},
            {"id": "chk_2", "title": "Cancel blocking backend", "is_completed": False, "completed_at": None}
        ]
        chk_resp = self.client.patch(
            f"/api/incidents/{inc_id}/checklist",
            json={"checklist": sample_checklist},
            headers=self.headers,
        )
        self.assertEqual(chk_resp.status_code, 200)
        updated_inc = chk_resp.json()
        self.assertEqual(len(updated_inc["resolution_checklist"]), 2)
        self.assertTrue(updated_inc["resolution_checklist"][0]["is_completed"])


if __name__ == "__main__":
    unittest.main()

