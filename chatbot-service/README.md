# chatbot-service (skeleton)

LangGraph + FastAPI + Gemini. Runs as given; the tools are where your work goes.

## Run it

```bash
cd chatbot-service
python -m venv .venv && . .venv/Scripts/activate   # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                                # then paste your Gemini key
uvicorn app.main:app --reload --port 8001
```

Get a free key at https://aistudio.google.com/apikey. The CRM service must be
running too (`docker compose up -d` in the repo root).

Smoke test:

```bash
curl -s http://localhost:8001/health
```

```bash
curl -s -X POST http://localhost:8001/chat -H "Content-Type: application/json" -d "{\"message\":\"hi, looking for a 2bhk in Whitefield\"}"
```

## Layout

| File | State | What it is |
| --- | --- | --- |
| `app/main.py` | given | `POST /chat` + `GET /health`, session id handling |
| `app/agent/graph.py` | given | agent node <-> ToolNode loop, `MemorySaver` checkpointer |
| `app/agent/prompts.py` | given, edit it | system prompt for the lead-capture flow |
| `app/agent/tools.py` | **your work** | `search_properties` is done; 7 tools are `NotImplementedError` |
| `app/crm_client.py` | given | async httpx client for every CRM endpoint you need |
| `app/config.py` | given | env config |

## Contract with the frontend

```
POST /chat  { "message": "...", "session_id": "optional" }
        ->  { "session_id": "...", "reply": "...", "lead_id": "... or null" }
```

State lives in the checkpointer keyed by `session_id`, so the browser only has
to remember that one string. Note `MemorySaver` is in-process: restarting the
server drops all conversations. Fine for the assignment, but say so in your
README if you keep it.
