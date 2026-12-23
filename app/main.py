"""HireNova: local-first full-stack workflow API and browser UI."""
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
import httpx
from .core import compare_skills
from .llm import summarize_description
from .store import create_job, get_job, init_db, list_analyses, list_jobs, save_analysis

ROOT = Path(__file__).resolve().parent.parent


class NewJob(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=2, max_length=120)
    description: str = Field(min_length=15, max_length=20000)


class AnalyzeRequest(BaseModel):
    profile_skills: list[str] = Field(min_length=1, max_length=60)
    use_llm: bool = False


def create_app(db_path: str | Path | None = None) -> FastAPI:
    database = Path(db_path or os.getenv("HIRENOVA_DB", ROOT / "data" / "hirenova.sqlite3"))
    init_db(database)
    app = FastAPI(title="HireNova AI Workflow", version="1.0.0")

    @app.get("/")
    def index():
        return FileResponse(ROOT / "static" / "index.html")

    @app.get("/health")
    def health():
        return {"status": "ok", "mode": "local-first"}

    @app.get("/api/jobs")
    def jobs():
        return list_jobs(database)

    @app.post("/api/jobs", status_code=201)
    def new_job(payload: NewJob):
        return create_job(database, payload.title, payload.description)

    @app.get("/api/jobs/{job_id}")
    def job_detail(job_id: str):
        row = get_job(database, job_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Job not found")
        return row

    @app.post("/api/jobs/{job_id}/analyze")
    async def analyze(job_id: str, payload: AnalyzeRequest):
        job = get_job(database, job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="Job not found")
        result = compare_skills(job["description"], payload.profile_skills)
        result["ai_summary"] = None
        result["model_used"] = False
        if payload.use_llm:
            try:
                result["ai_summary"] = await summarize_description(job["description"])
                result["model_used"] = True
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc
            except (httpx.HTTPError, KeyError, IndexError, TypeError) as exc:
                raise HTTPException(status_code=502, detail="LLM provider is unavailable or returned an invalid response") from exc
        save_analysis(database, job_id, result)
        return result

    @app.get("/api/jobs/{job_id}/analyses")
    def history(job_id: str):
        if get_job(database, job_id) is None:
            raise HTTPException(status_code=404, detail="Job not found")
        return list_analyses(database, job_id)

    return app


app = create_app()
