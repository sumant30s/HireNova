from fastapi.testclient import TestClient
from app.main import create_app


def test_end_to_end_job_workflow(tmp_path):
    with TestClient(create_app(tmp_path / 'jobs.sqlite3')) as client:
        assert client.get('/health').json()['status'] == 'ok'
        new = client.post('/api/jobs', json={'title': 'Backend Developer', 'description': 'Build Python and FastAPI services with PostgreSQL.'})
        assert new.status_code == 201
        job_id = new.json()['id']
        assert len(client.get('/api/jobs').json()) == 1
        analysis = client.post(f'/api/jobs/{job_id}/analyze', json={'profile_skills': ['Python', 'SQL'], 'use_llm': False})
        assert analysis.status_code == 200
        data = analysis.json()
        assert 'Python' in data['matched']
        assert 'FastAPI' in data['not_demonstrated']
        assert data['model_used'] is False
        assert len(client.get(f'/api/jobs/{job_id}/analyses').json()) == 1


def test_validation_and_missing_job(tmp_path):
    with TestClient(create_app(tmp_path / 'jobs.sqlite3')) as client:
        assert client.post('/api/jobs', json={'title': 'X', 'description': 'too short'}).status_code == 422
        assert client.post('/api/jobs/not-found/analyze', json={'profile_skills': ['SQL']}).status_code == 404
        assert client.get('/api/jobs/not-found/analyses').status_code == 404


def test_llm_is_opt_in_and_missing_key_is_clear(tmp_path, monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY', raising=False)
    with TestClient(create_app(tmp_path / 'jobs.sqlite3')) as client:
        job = client.post('/api/jobs', json={'title': 'AI Developer', 'description': 'Design Python automations and LLM workflows.'}).json()
        response = client.post(f'/api/jobs/{job["id"]}/analyze', json={'profile_skills': ['Python'], 'use_llm': True})
        assert response.status_code == 400
        assert len(client.get(f'/api/jobs/{job["id"]}/analyses').json()) == 0


def test_ui_served(tmp_path):
    with TestClient(create_app(tmp_path / 'jobs.sqlite3')) as client:
        response = client.get('/')
        assert response.status_code == 200
        assert 'HireNova' in response.text
