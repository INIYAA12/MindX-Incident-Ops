"""Security & Bug-Fix Regression Tests for MindX Incident Ops.

Covers:
1. Authentication enforcement (401 on protected routes, /api/auth/me identity accuracy, logout revocation).
2. Role-Based Access Control (Lead SRE vs Exam Ops Coordinator vs System Evaluator).
3. CORS origin restrictions.
4. CSV upload path traversal protection & empty numeric cell handling.
5. Unique incident ID generation under rapid consecutive calls.
6. Idempotent seeding (no duplicate metrics on restart).
7. Evidence severity/difference extraction & alert lifecycle transitions.
"""

import io
import sys
import tempfile
import unittest
from pathlib import Path
from starlette.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.api import datasets as datasets_api
from backend.app.database import db
from backend.app.main import app, seed_database_if_empty
from backend.app.ml.evidence import extract_evidence


class TestSecurityAndRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.TemporaryDirectory()
        cls._orig_db_path = db.DB_PATH
        cls._orig_upload_dir = datasets_api.UPLOAD_DIR
        db.configure_db(Path(cls._tmpdir.name) / "test_regressions.db")
        datasets_api.UPLOAD_DIR = Path(cls._tmpdir.name) / "uploads"
        datasets_api.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        cls.client = TestClient(app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)
        db.configure_db(cls._orig_db_path)
        datasets_api.UPLOAD_DIR = cls._orig_upload_dir
        cls._tmpdir.cleanup()

    def _login(self, username: str, password: str) -> dict[str, str]:
        resp = self.client.post("/api/auth/login", json={"username": username, "password": password})
        self.assertEqual(resp.status_code, 200)
        return {"Authorization": f"Bearer {resp.json()['access_token']}"}

    def test_protected_endpoints_require_authentication(self):
        for path in ("/api/auth/me", "/api/dashboard/summary", "/api/incidents", "/api/alerts", "/api/metrics"):
            resp = self.client.get(path)
            self.assertEqual(resp.status_code, 401, f"Expected 401 for unauthenticated GET {path}")

    def test_auth_me_returns_actual_user_and_logout_revokes_token(self):
        coord_headers = self._login("coordinator@mindx.local", "Proctor#2025")
        me_resp = self.client.get("/api/auth/me", headers=coord_headers)
        self.assertEqual(me_resp.status_code, 200)
        self.assertEqual(me_resp.json()["email"], "coordinator@mindx.local")
        self.assertEqual(me_resp.json()["role"], "Exam Ops Coordinator")

        logout_resp = self.client.post("/api/auth/logout", headers=coord_headers)
        self.assertEqual(logout_resp.status_code, 200)

        revoked_resp = self.client.get("/api/auth/me", headers=coord_headers)
        self.assertEqual(revoked_resp.status_code, 401)

    def test_rbac_restrictions_enforced(self):
        eval_headers = self._login("evaluator@mindx.local", "DemoEvaluator@2025")
        coord_headers = self._login("coordinator@mindx.local", "Proctor#2025")
        admin_headers = self._login("admin@mindx.local", "ExamOps@2025")

        inc_id = self.client.get("/api/incidents?limit=1", headers=eval_headers).json()["items"][0]["incident_id"]

        # Evaluator cannot mutate incident status or upload datasets
        status_denied = self.client.patch(
            f"/api/incidents/{inc_id}/status",
            json={"status": "investigating"},
            headers=eval_headers,
        )
        self.assertEqual(status_denied.status_code, 403)

        csv_bytes = (
            b"active_users,response_time_ms,cpu_usage_pct,memory_usage_pct,"
            b"db_query_time_ms,network_latency_ms,bandwidth_usage_pct,error_count\n"
            b"120,180,35,50,70,20,30,0\n"
        )

        # Coordinator cannot upload datasets; Admin can
        coord_upload = self.client.post(
            "/api/datasets/upload",
            files={"file": ("valid_coord.csv", io.BytesIO(csv_bytes), "text/csv")},
            headers=coord_headers,
        )
        self.assertEqual(coord_upload.status_code, 403)

        admin_upload = self.client.post(
            "/api/datasets/upload",
            files={"file": ("valid_admin.csv", io.BytesIO(csv_bytes), "text/csv")},
            headers=admin_headers,
        )
        self.assertEqual(admin_upload.status_code, 200)
        self.assertEqual(admin_upload.json()["valid_rows"], 1)

    def test_csv_upload_blocks_path_traversal_and_handles_empty_cells(self):
        admin_headers = self._login("admin@mindx.local", "ExamOps@2025")

        for bad_name in ("../escape.csv", "..\\escape.csv", "subdir/test.csv", "notes.txt"):
            resp = self.client.post(
                "/api/datasets/upload",
                files={"file": (bad_name, io.BytesIO(b"a,b\n1,2\n"), "text/csv")},
                headers=admin_headers,
            )
            self.assertEqual(resp.status_code, 400, f"Filename {bad_name} should be rejected")

        # Empty numeric cells should impute safely instead of marking valid rows malformed
        partial_csv = (
            b"active_users,response_time_ms,cpu_usage_pct,memory_usage_pct,"
            b"db_query_time_ms,network_latency_ms,bandwidth_usage_pct,error_count\n"
            b"220,1400,,60,1500,25,40,\n"
            b"240,1200,92,55,90,25,40,4\n"
        )
        resp = self.client.post(
            "/api/datasets/upload",
            files={"file": ("partial_cells.csv", io.BytesIO(partial_csv), "text/csv")},
            headers=admin_headers,
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["valid_rows"], 2)
        self.assertEqual(body["malformed_rows"], 0)
        sample_ids = [item["incident_id"] for item in body["sample_analyzed"]]
        self.assertEqual(len(sample_ids), len(set(sample_ids)), "Batch incident IDs must not collide")

    def test_cors_blocks_untrusted_origin(self):
        resp = self.client.options(
            "/api/health",
            headers={
                "Origin": "https://untrusted.example.com",
                "Access-Control-Request-Method": "GET",
            },
        )
        self.assertNotIn("access-control-allow-origin", {k.lower() for k in resp.headers})

    def test_seeding_is_idempotent(self):
        before_metrics = db.count_metrics()
        before_incidents = db.count_incidents()
        seed_database_if_empty()
        self.assertEqual(db.count_metrics(), before_metrics)
        self.assertEqual(db.count_incidents(), before_incidents)

    def test_evidence_populates_severity_and_alert_lifecycle(self):
        ev = extract_evidence({"cpu_usage_pct": 95.0, "response_time_ms": 1200.0}, "cpu_overload")
        self.assertTrue(all("severity" in item and "difference" in item for item in ev))

        coord_headers = self._login("coordinator@mindx.local", "Proctor#2025")
        alerts = self.client.get("/api/alerts?status=active", headers=coord_headers).json()["items"]
        if alerts:
            alert_id = alerts[0]["alert_id"]
            ack = self.client.patch(f"/api/alerts/{alert_id}", json={"status": "acknowledged"}, headers=coord_headers)
            self.assertEqual(ack.status_code, 200)
            self.assertEqual(ack.json()["status"], "acknowledged")


if __name__ == "__main__":
    unittest.main()
