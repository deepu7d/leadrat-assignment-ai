# chatbot-service (skeleton)

LangGraph + FastAPI + Gemini, dependencies managed with
[uv](https://docs.astral.sh/uv/) (`pyproject.toml` + `uv.lock`, no
`requirements.txt`). Runs as given; the tools are where your work goes.

## Run it

```bash
cd chatbot-service && uv sync
```

Copy `.env.example` to `.env` and paste your Gemini key, then:

```bash
uv run uvicorn app.main:app --reload --port 8001
```

`uv sync` creates `.venv` from `uv.lock` exactly; `uv run` uses it without any
activation step. Add a dependency with `uv add <package>` - never edit
`uv.lock` by hand.

Get a free key at https://aistudio.google.com/apikey. The CRM service must be
reachable too - see the repo root README.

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
| `pyproject.toml` / `uv.lock` | given | dependencies; `uv add` to extend, commit both files |

## Contract with the frontend

```
POST /chat  { "message": "...", "session_id": "optional" }
        ->  { "session_id": "...", "reply": "...", "lead_id": "... or null" }
```

State lives in the checkpointer keyed by `session_id`, so the browser only has
to remember that one string. Note `MemorySaver` is in-process: restarting the
server drops all conversations. Fine for the assignment, but say so in your
README if you keep it.

## Gotchas worth knowing

| Thing | Detail |
| --- | --- |
| Content blocks | With langchain-core 1.x, `AIMessage.content` is a *list of blocks*, not a string. Read `message.text` (see `_last_text` in `app/main.py`). |
| Tool errors | `ToolNode` re-raises whatever your tool raises, so an unhandled `CRMError` becomes a 500 for the whole `/chat` call. Return `{"error": "..."}` instead. |
| Tool return values | Non-string returns are JSON-encoded into the `ToolMessage`. `app/main.py` parses `create_lead`'s result to surface `lead_id`. |
| `503 UNAVAILABLE` from Gemini | Free-tier capacity, not your bug. Retry, or set `GEMINI_MODEL` to another flash model in `.env`. |
| Model choice | `GEMINI_MODEL` defaults to `gemini-2.5-flash`. Any Gemini model with tool-calling support works. |
