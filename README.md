# Real-estate lead-capture assignment

Everything in this repo is the **starter kit** for the assignment described in
[ASSIGNMENT.md](ASSIGNMENT.md). Read that file first.

```
.
├── ASSIGNMENT.md        <- the task, the rules and how you are graded
├── docker-compose.yml   <- Postgres + crm-service
├── crm-service/         <- GIVEN, complete. FastAPI + Postgres CRM with OpenAPI spec
├── chatbot-service/     <- GIVEN as a skeleton. LangGraph + FastAPI + Gemini, tools are TODO
└── (you create)         <- public-chat/ and admin-web/ Vite + React apps
```

## Quickstart

```bash
docker compose up -d --build
```

* CRM API: http://localhost:8000/docs
* 100 properties and 10 broker agents are seeded automatically; `leads` and
  `site_visits` start empty.

```bash
curl http://localhost:8000/health
```

Then the chatbot skeleton:

```bash
cd chatbot-service
python -m venv .venv && . .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env    # paste your own Gemini key from https://aistudio.google.com/apikey
uvicorn app.main:app --reload --port 8001
```

Service docs: [crm-service/README.md](crm-service/README.md),
[chatbot-service/README.md](chatbot-service/README.md).
