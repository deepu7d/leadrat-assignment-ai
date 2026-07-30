# Assignment: AI chatbot that captures real-estate leads

**Level:** junior · **Time budget:** 2 days (about 12-14 focused hours) ·
**Stack:** Python (FastAPI, LangGraph, Gemini) + React (Vite)

---

## 1. What you are building

A visitor lands on a public website, opens a chat widget and is asked for their
**name** and **phone number**. That creates a **lead** in the CRM. From then on
the chatbot helps them:

* find properties that match what they want (city / locality, BHK, budget,
  ready-to-move vs under-construction),
* book a **site visit** with a **broker agent** at a specific time,
* see and **cancel** their booked visits,
* and quietly record what they are looking for in the lead's `notes`.

Separately, an internal **admin web app** shows the leads that came in and the
property inventory.

Three pieces are yours:

| # | Deliverable | Where |
| --- | --- | --- |
| A | Finish the chatbot agent (tools + prompt) | `chatbot-service/` |
| B | Public chat web app | new folder `public-chat/` (Vite + React) |
| C | Admin web app | new folder `admin-web/` (Vite + React) |

---

## 2. What you are given

| Given | State | Notes |
| --- | --- | --- |
| `crm-service/` | **Complete** | FastAPI + Postgres CRM. CRUD for properties, leads, broker-agents, site-visits. Filtering, sorting, pagination on every list endpoint. OpenAPI at `/docs` and in `crm-service/openapi.json`. |
| `docker-compose.yml` | Complete | Postgres + crm-service, migrations and seeding run on startup. |
| Seed data | Complete | 100 properties, 10 broker agents. `leads` and `site_visits` start empty - they should fill up as you test. |
| `chatbot-service/` | **Skeleton** | LangGraph graph, FastAPI `/chat`, Gemini wiring and a full CRM HTTP client are done. 7 of the 8 agent tools raise `NotImplementedError`. |

Do not modify `crm-service/` unless you have a real reason - if you do, say why
in your README. Everything you need is already exposed by its API.

Read [`crm-service/README.md`](crm-service/README.md) for the API conventions
and [`chatbot-service/README.md`](chatbot-service/README.md) for the skeleton
tour.

---

## 3. Setup (should take under 20 minutes)

Prerequisites: Docker Desktop, [uv](https://docs.astral.sh/uv/) (it installs
Python 3.13 for you), Node 20+, and a free Gemini API key from
https://aistudio.google.com/apikey.

Install uv:

```bash
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Start Postgres:

```bash
docker compose up -d postgres
```

Start the CRM service:

```bash
cd crm-service && uv sync && uv run alembic upgrade head && uv run python -m app.seed
```

```bash
uv run uvicorn app.main:app --reload --port 8000
```

```bash
curl http://localhost:8000/health
```

```bash
curl "http://localhost:8000/properties?type=2BHK&location=Whitefield&page_size=2"
```

(Alternative: `docker compose --profile crm-service up -d --build` runs the CRM
service in Docker instead, migrations and seeding included.)

Start the chatbot skeleton in a second terminal:

```bash
cd chatbot-service && uv sync
```

Copy `chatbot-service/.env.example` to `.env`, paste your Gemini key, then:

```bash
uv run uvicorn app.main:app --reload --port 8001
```

```bash
curl -s -X POST http://localhost:8001/chat -H "Content-Type: application/json" -d "{\"message\":\"show me a 2bhk in Whitefield\"}"
```

If that returns a reply, the whole chain (React -> chatbot -> Gemini -> CRM) is
ready for you to build on.

Python dependency rules: both services are uv projects. Add packages with
`uv add <package>`, run everything through `uv run ...`, and commit both
`pyproject.toml` and `uv.lock`. Do not add a `requirements.txt`, do not
hand-edit `uv.lock`.

---

## 4. Part A - finish the chatbot (`chatbot-service/`)

`app/agent/tools.py` has `search_properties` implemented as a worked example.
Implement the rest with the same shape, using the `crm` client in
`app/crm_client.py`:

| Tool | Must do |
| --- | --- |
| `create_lead` | `POST /leads` with name + phone (+ email/notes if known). Return the `lead_id`. |
| `save_lead_notes` | Append to the lead's `notes`. `PATCH /leads/{id}` **overwrites** `notes`, so read the lead first and merge. |
| `set_interested_property` | Set `interested_property_id` on the lead. |
| `find_available_brokers` | `GET /broker-agents/available?date=...&slot_minutes=...`. Handle "nobody is free". |
| `book_site_visit` | `POST /site-visits`. A 409 means that broker is already booked around that time - turn it into a friendly "that slot is taken, want another?". |
| `list_site_visits` | The lead's `SCHEDULED` visits, oldest first. |
| `cancel_site_visit` | `POST /site-visits/{id}/cancel`. |

Behaviour requirements:

1. **Name and phone number come first.** The agent must not search properties,
   book anything, or answer product questions before both are captured, and the
   lead must exist in the CRM before the conversation continues.
2. Exactly **one** lead per conversation. Do not create a second one on later turns.
3. Every property, price, broker and slot the bot mentions must come from a tool
   result. No invented inventory.
4. UUIDs are never shown to the visitor.
5. Relative times work: "tomorrow at 4pm" must resolve to a real ISO timestamp.
6. A failing tool call produces an apology and a retry offer, not a 500.
7. Requirements the visitor mentions (budget, locality, BHK, timeline) end up in
   the lead's `notes`.

You own `app/agent/prompts.py` - tune it. If you change the graph (for example
to hard-block search until the lead exists, instead of trusting the prompt),
explain the change in your README.

---

## 5. Part B - public chat web app (`public-chat/`)

Vite + React (TypeScript preferred, JavaScript accepted).

Required:

* A pre-chat gate: **name** and **phone number**, both validated (phone: digits,
  optional `+`, 10-15 characters). The chat does not open until the lead is
  created in the CRM.
* A chat window: message list (visitor vs bot are visually distinct), input box,
  send on Enter, a "thinking" indicator while `/chat` is in flight, and readable
  errors when the request fails.
* `session_id` handling: the first `POST /chat` omits it, every later turn sends
  the one the server returned. Keep it in `sessionStorage` so a refresh does not
  start a new conversation.
* Works on a phone-sized viewport.

You may create the lead either by calling the chatbot (recommended - send the
name and phone as the opening turn and let `create_lead` run) or by calling
`POST /leads` from the browser. Either way the CRM must hold exactly one lead
for that visitor.

Not required: authentication, styling frameworks, streaming responses, message
persistence beyond `session_id`.

---

## 6. Part C - admin web app (`admin-web/`)

Vite + React. A separate app (or a separate route tree - your call, say which in
the README). It talks to the CRM directly.

Required:

* **Leads list** - paginated table showing name, phone, status, interested
  property, created date; a detail view (drawer, modal or page) showing `notes`
  and that lead's site visits; and the ability to change a lead's `status`.
* **Properties list** - paginated table or card grid with name, location, price,
  type, area, availability and construction status.
* **Site visits list** - lead, broker, property, date, status.
* Honest loading and empty states. `total` and `pages` come from the API, do not
  count rows client-side.

---

## 7. Bonus (only after A, B and C work)

| Bonus | What we look for |
| --- | --- |
| Search + filters in the admin app | Server-side filters wired to the CRM query params (text search, status, price range, BHK), not client-side filtering of one page |
| Containerize + host the chatbot service | A `Dockerfile` for `chatbot-service`, added to `docker-compose.yml`, plus a live URL (Render / Railway / Fly / Cloud Run free tiers all work). Key stays in env vars, never committed |
| Lead funnel in the admin app | Count per stage (NEW -> CONTACTED -> SITE_VISIT_DONE, plus cancelled / dropped) with conversion percentages. `GET /leads?status=X&page_size=1` gives you each count in `total` |

---

## 8. Rules

* Use AI assistants freely, but you must be able to explain every line you
  submit. We will ask.
* Commit as you go, with readable messages. A single "final commit" scores badly.
* Never commit `.env` or your Gemini key.
* If you run out of time, ship less but working, and list what is missing in
  your README. An honest gap costs less than a broken feature.

---

## 9. Submission

A public Git repo (or a zip without `node_modules` / `.venv`) containing
`chatbot-service/`, `public-chat/`, `admin-web/` and a root `README.md` that has:

1. Exact run steps for all four services, in order, on a clean machine.
2. What works, what does not, what you would do next.
3. Any design decision worth defending (prompt structure, graph changes, state
   handling, how you gated name/phone capture).
4. A short recording or 3-4 screenshots of: lead capture, a property search, a
   booked visit, and the lead visible in the admin app.

Submission checklist:

- [ ] `docker compose up -d postgres` + `uv sync` + your steps work from a fresh clone
- [ ] Chatbot refuses to search before it has name + phone
- [ ] A conversation produces exactly one lead in `GET /leads`
- [ ] A booked visit appears in `GET /site-visits` with the right broker and time
- [ ] Cancelling in chat flips the visit to `CANCELLED` and the lead to `SITE_VISIT_CANCELLED`
- [ ] Admin app lists leads, properties and site visits with working pagination
- [ ] No secrets in the repo

---

## 10. How you are graded

| Area | Weight | What earns the marks |
| --- | --- | --- |
| Chatbot tools + graph | 30% | All tools work, errors handled as data, no duplicate leads, correct CRM writes |
| Conversation quality | 15% | Name/phone gate holds, no hallucinated inventory, relative dates resolved, replies short and useful |
| Public chat app | 15% | Gate + validation, session handling, loading/error states, mobile-friendly |
| Admin app | 20% | Leads / properties / site visits, server-side pagination, lead detail with notes, status change |
| Code quality + docs | 10% | Sensible structure, no dead code, README someone else can follow |
| Bonus | 10% | Any of section 7 |

Fast fails: secrets committed; `uv sync` / `npm install` cannot run;
chatbot invents properties instead of calling tools; leads never reach the CRM.

---

## 11. Troubleshooting

| Symptom | Fix |
| --- | --- |
| `uv: command not found` | install uv (section 3), then reopen the terminal |
| `ModuleNotFoundError` although the package is in `pyproject.toml` | you ran bare `python`/`uvicorn`; use `uv run ...`, and `uv sync` after pulling |
| `/chat` 500s with "GEMINI_API_KEY is not set" | copy `.env.example` to `.env` and paste your key, then restart uvicorn |
| `/chat` 500s with `503 UNAVAILABLE` | Gemini free-tier capacity. Retry, or change `GEMINI_MODEL` in `.env` |
| `/chat` returns "Sorry, I did not catch that" | the model replied with content blocks, not a plain string - read `AIMessage.text`, not `.content` |
| `/chat` 500s after a tool call | `ToolNode` re-raises tool exceptions; catch `CRMError` in the tool and return `{"error": ...}` |
| Chatbot tools fail with connection errors | CRM must be up: `docker compose ps`, and `CRM_BASE_URL` must be `http://localhost:8000` when the chatbot runs on your host |
| Browser console shows CORS errors | both given services allow all origins by default; check you are calling the right port (8000 CRM, 8001 chatbot) |
| `POST /site-visits` returns 409 | that broker already has a visit within an hour of that time - call `GET /broker-agents/available` first |
| `POST /site-visits` returns 422 | one of `lead_id` / `broker_id` / `property_id` does not exist |
| Conversation lost its history | `MemorySaver` is in-process; restarting the chatbot server wipes it. Same session, same `session_id`, no restart |
| `password authentication failed for user "crm"` from the host | you already have a native PostgreSQL listening on 5432, so `localhost:5432` reaches the wrong server. Stop that service, or map the container to `5433:5432` and update `DATABASE_URL` |
| Want a clean database | `docker compose down -v && docker compose up -d postgres`, then re-run migrations + seed |
