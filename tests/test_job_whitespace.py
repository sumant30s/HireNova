from fastapi.testclient import TestClient
from app.main import create_app


def test_jobs_validate_trimmed_input(tmp_path):
    with TestClient(create_app(tmp_path / "jobs.db")) as client:
        description = "Build a Python service with PostgreSQL."
        for title, body in [("    ", description), (" A ", description),
                            ("Developer", " " * 16), ("Developer", "    too short    ")]:
            response = client.post("/api/jobs", json={"title": title, "description": body})
            assert response.status_code == 422
        assert client.get("/api/jobs").json() == []
        saved = client.post("/api/jobs", json={"title": "  Developer ", "description": f" {description} "})
        assert saved.status_code == 201
        assert saved.json()["title"] == "Developer"
        assert saved.json()["description"] == description
