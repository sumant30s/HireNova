# HireNova — AI Job Workflow Workbench

A small **full-stack, local-first portfolio app** for managing job descriptions, comparing demonstrated skills with role requirements, and automating a repeatable analysis workflow. It is built with **Python, FastAPI, Pydantic, SQLite, a browser dashboard, pytest, and optional LLM/MCP integrations**.

This educational project was created **with AI coding assistance**. Read the source, run the tests, and change it yourself before describing it as your independent engineering work.

## What it does

- Saves job descriptions in a local SQLite database through validated REST API endpoints.
- Extracts a **bounded, explicit skill vocabulary** and returns matched and not-demonstrated skills, with transparent explanations. The percentage is vocabulary coverage, **not an ATS score**.
- Shows saved jobs and analysis results through a responsive browser dashboard.
- Optionally calls an LLM to summarize job requirements **only when you enable it and configure an API key**. Without a key, the fully functional deterministic workflow works offline.
- Exposes two **local MCP tools** to list saved jobs and analyze a job against a list of skills, using the official MCP Python SDK's v1 API.
- Includes unit tests, an end-to-end API test, four deterministic regression fixtures, and GitHub Actions CI.

## Architecture

```text
Browser dashboard ─► FastAPI + Pydantic ─► SQLite jobs and analysis history
                           │
                           ├──► deterministic skill matching
                           └──► optional, consented external LLM summary
Local MCP client ─► stdio MCP server ──► same SQLite + matching module
```

## Start locally (Windows PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000**. API documentation is at **http://127.0.0.1:8000/docs**.

On macOS/Linux use `python3 -m venv .venv`, `source .venv/bin/activate`, and the same pip/Uvicorn commands.

## Run tests and evaluation

```bash
python -m pytest -q
python -m scripts.evaluate
```

Fixtures test the deterministic vocabulary matcher, **not model quality**. No external API request is made by these tests.

## Enable optional LLM summaries

An external request sends the saved **job description** to OpenAI. Only enable it when you have permission to share this text. No resumes, secrets, or profile details are sent by this feature.

```powershell
$env:OPENAI_API_KEY="YOUR_API_KEY"
$env:OPENAI_MODEL="gpt-4.1-mini"
python -m uvicorn app.main:app --reload
```

Check the box in the browser to request a live summary. This path requires a valid model and key; a successful model call is **not included** in the offline test evidence. Never commit credentials.

## Run the MCP server (optional)

```powershell
python -m pip install -r requirements-mcp.txt
python -m app.mcp_server
```

Configure your local MCP client with command `python` and args `-m app.mcp_server`, and set its working directory to this repository. It uses **stdio**, is intended for trusted **local clients only**, and offers these read-only tools: `list_saved_jobs`, `check_job_skill_coverage`. The MCP server implementation follows SDK v1 (`mcp.server.fastmcp`); upgrade with care when moving to the v2 SDK.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Basic health check |
| POST | `/api/jobs` | Save job text |
| GET | `/api/jobs` | List saved jobs |
| GET | `/api/jobs/{id}` | Retrieve a job |
| POST | `/api/jobs/{id}/analyze` | Compare documented skills, optionally summarize with an LLM |
| GET | `/api/jobs/{id}/analyses` | Read prior analysis runs |

Example request:

```json
{"profile_skills":["Python","FastAPI","SQL","Git"],"use_llm":false}
```

## Engineering notes / limitations

- **Not a hiring predictor, resume ATS scanner, automated job applicant, or production multi-user service.**
- Skills coverage only detects a fixed vocabulary; it does not determine whether a person is qualified.
- No user accounts, authorization, encryption at rest, rate limiting, or privacy consent management. **Run only locally**; do not expose to the internet without engineering these controls.
- The LLM integration is optional and is not used by the deterministic scoring workflow. No model was trained or fine-tuned in this project.
- SQLite is suitable for this local demo, not a multi-instance distributed platform.
- Tests do not validate provider-specific response accuracy or MCP client interoperability.

## Interview walkthrough

1. Explain how Pydantic validates job inputs before database insertion.
2. Show how `compare_skills` maps aliases to normalized terms and avoids pretending to score hiring eligibility.
3. Run the tests and evaluation fixtures, then explain what they do **not** prove.
4. Discuss why live LLM requests are opt-in and why API keys stay server-side.
5. Demo the MCP tools using a trusted local client after installing the optional SDK.

Created as an AI-assisted portfolio demonstration; contributions and real-world experience should be described accurately.
