import unittest
from fastapi.testclient import TestClient
from app.main import app


class HealthTests(unittest.TestCase):
    def test_health_contract(self):
        with TestClient(app) as client:
            response = client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "status": "ok", "service": "ExamGraph API", "version": "0.1.0"
        })

    def test_unimplemented_route_is_not_a_fake_success(self):
        with TestClient(app) as client:
            response = client.post("/api/nonexistent-endpoint", json={})
            wrong_method = client.post("/api/schedule", json={})
        self.assertEqual(response.status_code, 404)
        self.assertEqual(wrong_method.status_code, 405)
