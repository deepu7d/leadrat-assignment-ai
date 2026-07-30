# Real-estate lead-capture assignment

Everything in this repo is the **starter kit** for the assignment described in
[ASSIGNMENT.md](ASSIGNMENT.md). Read that file first.

```
.
├── ASSIGNMENT.md        <- the task, the rules and how you are graded
├── docker-compose.yml   <- Postgres (always) + crm-service (behind a profile)
├── crm-service/         <- GIVEN, complete. FastAPI + Postgres CRM with OpenAPI spec
├── chatbot-service/     <- GIVEN as a skeleton. LangGraph + FastAPI + Gemini, tools are TODO
└── (you create)         <- public-chat/ and admin-web/ Vite + React apps
```

Both Python services use [uv](https://docs.astral.sh/uv/) for dependencies:
`pyproject.toml` + `uv.lock`, no `requirements.txt`. Install uv once:

```bash
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

(macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`)

## Quickstart

1. Database:

```bash
docker compose up -d postgres
```

2. CRM service (Python 3.13, installed by uv):

```bash
cd crm-service && uv sync && uv run alembic upgrade head && uv run python -m app.seed
```

```bash
uv run uvicorn app.main:app --reload --port 8000
```

* API docs: http://localhost:8000/docs
* 100 properties and 10 broker agents are seeded; `leads` and `site_visits` start empty.

Prefer it fully containerised instead of steps 1-2? `docker compose --profile crm-service up -d --build`
runs migrations, seeding and uvicorn inside the container.

3. Chatbot skeleton:

```bash
cd chatbot-service && uv sync
```

Copy `.env.example` to `.env`, paste your own Gemini key
(https://aistudio.google.com/apikey), then:

```bash
uv run uvicorn app.main:app --reload --port 8001
```

```bash
curl http://localhost:8001/health
```

Service docs: [crm-service/README.md](crm-service/README.md),
[chatbot-service/README.md](chatbot-service/README.md).
