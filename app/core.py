"""Deterministic, auditable job-skill analysis; not an ATS scoring algorithm."""
import re
from typing import Iterable

# Small intentionally explicit vocabulary. Expand it as a data-quality task.
TERMS: dict[str, tuple[str, ...]] = {
    "Python": ("python",),
    "JavaScript": ("javascript", "js"),
    "TypeScript": ("typescript",),
    "React": ("react", "react.js", "reactjs"),
    "FastAPI": ("fastapi",),
    "REST APIs": ("rest api", "restful api", "rest apis", "http api"),
    "SQL": ("sql",),
    "PostgreSQL": ("postgresql", "postgres"),
    "Redis": ("redis",),
    "Docker": ("docker",),
    "Git": ("git", "git version control"),
    "GitHub Actions": ("github actions",),
    "pytest": ("pytest",),
    "LLMs": ("llm", "llms", "large language model", "large language models"),
    "MCP": ("mcp", "model context protocol"),
    "Automation": ("automation", "automations", "automated"),
    "AI Evaluation": ("model evaluation", "llm evaluation", "model evals", "ai evaluation"),
    "Pydantic": ("pydantic",),
    "Celery": ("celery",),
    "Azure": ("azure",),
}


def _contains(text: str, alias: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", text.lower()) is not None


def extract_skills(text: str) -> list[str]:
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return [name for name, aliases in TERMS.items() if any(_contains(text, alias) for alias in aliases)]


def compare_skills(job_description: str, profile_skills: Iterable[str]) -> dict:
    required = extract_skills(job_description)
    profile_text = " ".join(profile_skills)
    held = set(extract_skills(profile_text))
    matched = [name for name in required if name in held]
    gaps = [name for name in required if name not in held]
    return {
        "requirements_detected": required,
        "matched": matched,
        "not_demonstrated": gaps,
        "coverage_percent": round(100 * len(matched) / len(required)) if required else None,
        "next_actions": [f"Build a small example demonstrating {name}." for name in gaps[:3]],
        "disclaimer": "Vocabulary-based coverage only; not an ATS score or hiring prediction.",
    }
