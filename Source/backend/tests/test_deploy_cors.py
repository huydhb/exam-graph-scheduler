"""Kiểm thử cấu hình CORS triển khai và tính hợp lệ file cấu hình Render/Vercel (Tuần 5)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app, parse_cors_origins

REPO_ROOT = Path(__file__).resolve().parents[3]


class DeployAndCorsTests(unittest.TestCase):
    def test_parse_cors_origins_rejects_wildcard_and_normalizes(self) -> None:
        self.assertEqual(parse_cors_origins(None), [])
        self.assertEqual(parse_cors_origins(""), [])
        self.assertEqual(parse_cors_origins("*"), [])
        self.assertEqual(parse_cors_origins("https://*"), [])
        self.assertEqual(parse_cors_origins("https://*.vercel.app"), [])
        self.assertEqual(parse_cors_origins("https://examgraph.vercel.app/timetable"), [])
        self.assertEqual(parse_cors_origins("https://examgraph.vercel.app?x=1"), [])
        self.assertEqual(parse_cors_origins("https://examgraph.vercel.app#top"), [])
        self.assertEqual(parse_cors_origins("https://user:pass@examgraph.vercel.app"), [])
        self.assertEqual(parse_cors_origins("https://@examgraph.vercel.app"), [])
        self.assertEqual(parse_cors_origins("https://examgraph.vercel.app:abc"), [])
        self.assertEqual(
            parse_cors_origins("HTTPS://EXAMGRAPH.VERCEL.APP"),
            ["https://examgraph.vercel.app"],
        )
        self.assertEqual(
            parse_cors_origins(
                " HTTPS://EXAMGRAPH.VERCEL.APP/ , *, https://*, ftp://bad.test, "
                "https://examgraph.vercel.app/timetable, https://examgraph.vercel.app "
            ),
            ["https://examgraph.vercel.app"],
        )
        self.assertEqual(
            parse_cors_origins("https://a.vercel.app/,HTTP://127.0.0.1:5173/"),
            ["https://a.vercel.app", "http://127.0.0.1:5173"],
        )

    def test_default_localhost_app_does_not_enable_cors(self) -> None:
        local_app = create_app(cors_origins=[])
        with TestClient(local_app) as client:
            res = client.get("/api/health", headers={"Origin": "https://examgraph.vercel.app"})
            self.assertEqual(res.status_code, 200)
            self.assertNotIn("access-control-allow-origin", res.headers)

    def test_deploy_app_allows_only_configured_origin_and_exposes_excel_headers(self) -> None:
        allowed_origin = "https://examgraph.vercel.app"
        deploy_app = create_app(cors_origins=[allowed_origin, "*"])
        with TestClient(deploy_app) as client:
            ok = client.get("/api/health", headers={"Origin": allowed_origin})
            self.assertEqual(ok.status_code, 200)
            self.assertEqual(ok.headers.get("access-control-allow-origin"), allowed_origin)
            exposed = ok.headers.get("access-control-expose-headers", "")
            self.assertIn("Content-Disposition", exposed)
            self.assertIn("X-Subject-Count", exposed)

            preflight = client.options(
                "/api/runs",
                headers={
                    "Origin": allowed_origin,
                    "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Headers": "Content-Type",
                },
            )
            self.assertEqual(preflight.status_code, 200)
            self.assertEqual(preflight.headers.get("access-control-allow-origin"), allowed_origin)

            blocked = client.get("/api/health", headers={"Origin": "https://attacker.example"})
            self.assertEqual(blocked.status_code, 200)
            self.assertNotIn("access-control-allow-origin", blocked.headers)

    def test_render_and_vercel_deploy_config_files_are_valid(self) -> None:
        render_yaml = REPO_ROOT / "render.yaml"
        self.assertTrue(render_yaml.exists(), "Thiếu render.yaml ở gốc repo.")
        render_text = render_yaml.read_text(encoding="utf-8")
        self.assertIn("rootDir: Source/backend", render_text)
        self.assertIn("healthCheckPath: /api/health", render_text)
        self.assertIn("EXAMGRAPH_CORS_ORIGINS", render_text)

        vercel_json = REPO_ROOT / "Source" / "frontend" / "vercel.json"
        self.assertTrue(vercel_json.exists(), "Thiếu Source/frontend/vercel.json.")
        config = json.loads(vercel_json.read_text(encoding="utf-8"))
        self.assertEqual(
            config.get("rewrites"),
            [{"source": "/(.*)", "destination": "/index.html"}],
        )

        self.assertTrue((REPO_ROOT / "Source" / "backend" / ".env.example").exists())
        self.assertTrue((REPO_ROOT / "Source" / "frontend" / ".env.example").exists())
        self.assertTrue((REPO_ROOT / "Release" / "DEPLOY.md").exists())


if __name__ == "__main__":
    unittest.main()
