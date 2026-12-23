# HireNova

Compare a list of skills with a job description, see exactly which terms matched and save the result in SQLite. The default workflow runs locally without a model key.

**Example** — A role mentions Python, FastAPI, REST APIs, PostgreSQL and pytest. Listing all except PostgreSQL returns [this response](docs/example-analysis.json) with 80% vocabulary coverage. The percentage measures recognized terms only. It cannot predict hiring outcomes.

[Matcher](app/core.py) · [API tests](tests/test_api.py) · [CI](https://github.com/sumant30s/HireNova/actions)

## Start on Windows

From the repository root with Python 3.12 installed, run these commands in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000/) or [interactive API docs](http://127.0.0.1:8000/docs). This is a single-user project without authentication. Keep it on localhost. Use sample data.

## Example result

| Matched | Still to demonstrate | Vocabulary coverage |
| --- | --- | --- |
| Python, FastAPI, REST APIs, pytest | PostgreSQL | 4 of 5 terms · 80% |

The matcher recognizes aliases such as `postgres` and `postgresql`. It uses word boundaries so `NoSQL` does not count as `SQL`. When it finds no recognized requirements, coverage is `null`.

![HireNova dashboard showing the sample job and its four matched skills](docs/workflow.png)

## Follow a request

```mermaid
flowchart LR
  UI["static/index.html"] --> API["app/main.py · FastAPI"]
  API --> Match["app/core.py · skill comparison"]
  API --> Store["app/store.py"]
  Store --> DB[("SQLite")]
  API -. opt in .-> LLM["app/llm.py · summary"]
  MCP["app/mcp_server.py"] --> Match
  MCP --> Store
```

SQLite stores the original descriptions separately from comparison results. The index on `analyses.job_id` supports history queries. The saved result is a JSON snapshot. Adding a vocabulary version would make changes to past and present comparisons easier to explain.

```mermaid
erDiagram
  jobs ||--o{ analyses : has
  jobs {
    TEXT id PK
    TEXT title
    TEXT description
    TEXT created_at
  }
  analyses {
    TEXT id PK
    TEXT job_id FK
    TEXT output_json
    TEXT created_at
  }
```

## Try the API

In a second PowerShell terminal, run the following with the server running.

```powershell
$base = "http://127.0.0.1:8000/api/jobs"
$body = @{
  title = "Python Backend Developer"
  description = "Build REST APIs with Python and FastAPI. Store job records in PostgreSQL and write tests with pytest."
} | ConvertTo-Json
$job = Invoke-RestMethod -Uri $base -Method Post -Body $body -ContentType "application/json"
$skills = @{profile_skills=@("Python","FastAPI","REST APIs","pytest"); use_llm=$false} | ConvertTo-Json
Invoke-RestMethod -Uri "$base/$($job.id)/analyze" -Method Post -Body $skills -ContentType "application/json"
Invoke-RestMethod -Uri "$base/$($job.id)/analyses"
```

| Route | Result |
| --- | --- |
| GET /health | Local service status |
| GET /api/jobs | Up to 100 jobs, newest first |
| POST /api/jobs | 201 with a saved title and description |
| GET /api/jobs/{id} | One job or 404 |
| POST /api/jobs/{id}/analyze | Comparison with matched skills and gaps |
| GET /api/jobs/{id}/analyses | Latest 20 results for a job |

Invalid payloads return 422. A summary request without a configured key returns 400. The summary sends job text to an external provider only when requested. Use authorized text and store keys outside the repository.

## Verification and optional integrations

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m scripts.evaluate
```

The workflow runs tests and four deterministic examples on pushes and pull requests. Pull requests also exercise the dashboard in Chromium and attach a screenshot as the `dashboard-preview` artifact for seven days. To reproduce the dashboard screenshot, install Playwright in the same environment and run the helper below. It starts its own temporary server and database.

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe scripts/capture_demo.py
```

The helper writes `docs/workflow.png`. Inspect it before publishing. Optional settings are listed in [.env.example](.env.example). Set them in the process environment. The default command does not read a dotenv file.

For a trusted local MCP client, install `requirements-mcp.txt` and run `python -m app.mcp_server` using the virtual environment. The offline tests do not verify live model output or MCP client compatibility.

For a local summary, set `OPENAI_API_KEY` in the server environment and enable the opt-in checkbox. Leave it unchecked to keep job text local. The two read-only MCP tools are `list_saved_jobs` and `check_job_skill_coverage`.

This educational project was developed with AI coding assistance.
