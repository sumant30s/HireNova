"""Optional STDIO MCP server for local clients (official MCP Python SDK v1)."""
import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from .core import compare_skills
from .store import get_job, init_db, list_jobs

DB_PATH = Path(os.getenv("HIRENOVA_DB", Path(__file__).resolve().parent.parent / "data" / "hirenova.sqlite3"))
init_db(DB_PATH)
mcp = FastMCP("HireNova Workflow Tools")


@mcp.tool()
def list_saved_jobs() -> list[dict]:
    """List locally saved jobs (read-only)."""
    return [{"id": row["id"], "title": row["title"]} for row in list_jobs(DB_PATH)]


@mcp.tool()
def check_job_skill_coverage(job_id: str, skills: list[str]) -> dict:
    """Compare declared skills with a saved job using explainable keyword matching."""
    job = get_job(DB_PATH, job_id)
    if job is None:
        return {"error": "Job not found"}
    return compare_skills(job["description"], skills)


if __name__ == "__main__":
    mcp.run(transport="stdio")
