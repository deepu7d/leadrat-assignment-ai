# crm-service

FastAPI + PostgreSQL + SQLAlchemy 2 (async) + Alembic, dependencies managed with
[uv](https://docs.astral.sh/uv/) (`pyproject.toml` + `uv.lock`, no
`requirements.txt`). No authentication - it is meant to run on your machine.

* Swagger UI: http://localhost:8000/docs
* ReDoc: http://localhost:8000/redoc
* Spec file: [`openapi.json`](openapi.json) (regenerate with `python scripts/export_openapi.py`)

## Run

### Option 1 - API on your host, Postgres in Docker (best for development)

```bash
docker compose up -d postgres
```

```bash
cd crm-service && uv sync
```

Copy `.env.example` to `.env`, then:

```bash
uv run alembic upgrade head
```

```bash
uv run python -m app.seed
```

```bash
uv run uvicorn app.main:app --reload --port 8000
```

`uv sync` builds `.venv` from `uv.lock` exactly - no `pip install`, no manual
venv activation. Prefix commands with `uv run` and uv picks the right
interpreter (Python 3.13, see `.python-version`).

If you already run PostgreSQL natively on 5432, `localhost:5432` will hit that
server instead of the container and you get
`password authentication failed for user "crm"`. Stop the native service, or
publish the container on `5433:5432` and point `DATABASE_URL` at 5433.

### Option 2 - everything in Docker

```bash
docker compose --profile crm-service up -d --build
```

The `crm-service` container is behind a Compose profile, so a plain
`docker compose up -d` only starts Postgres. In the container the entrypoint runs
`alembic upgrade head` and applies `db/seed.sql` (100 properties, 10 broker
agents, no leads, no site visits) before starting uvicorn.

## Data model

```
properties      id, name, location, price, type(1BHK|2BHK|3BHK), saleable_area_sqft,
                available_from(date), description, construction_status(under-construction|completed)

leads           id, name*, phone_number*, email, interested_property_id -> properties,
                status(NEW|CONTACTED|SITE_VISIT_DONE|SITE_VISIT_CANCELLED|DROPPED), notes

broker_agents   id, name, phone_number(unique), email(unique)

site_visits     id, lead_id -> leads, broker_id -> broker_agents, property_id -> properties(optional),
                date(timestamptz), status(SCHEDULED|COMPLETED|CANCELLED), notes
```

Every table also has `created_at` / `updated_at`. `* = required`.

## Endpoints

| Method | Path | Notes |
| --- | --- | --- |
| GET | `/health` | also pings the DB |
| GET | `/properties` | filter + sort + paginate |
| POST | `/properties` | |
| GET/PATCH/DELETE | `/properties/{id}` | |
| GET | `/leads` | filter + sort + paginate, embeds `interested_property` |
| POST | `/leads` | `name` + `phone_number` required |
| GET/PATCH/DELETE | `/leads/{id}` | `PATCH` overwrites `notes` |
| GET | `/broker-agents` | filter + sort + paginate |
| GET | `/broker-agents/available?date=&slot_minutes=` | brokers with no SCHEDULED visit in that window |
| POST | `/broker-agents` | 409 on duplicate phone/email |
| GET/PATCH/DELETE | `/broker-agents/{id}` | |
| GET | `/site-visits` | filter + sort + paginate, embeds lead / broker / property |
| POST | `/site-visits` | 409 if the broker is busy, 422 if a referenced id does not exist |
| PATCH | `/site-visits/{id}` | reschedule; re-runs the clash check |
| POST | `/site-visits/{id}/cancel` | soft cancel, keeps the row |
| POST | `/site-visits/{id}/complete` | marks the visit done |
| DELETE | `/site-visits/{id}` | hard delete, prefer `/cancel` |

### List conventions

Every list endpoint accepts:

| Param | Meaning |
| --- | --- |
| `page`, `page_size` | 1-based paging, `page_size` max 200 |
| `paginate=false` | skip paging and return every matching row |
| `sort_by`, `sort_order` | `sort_order` is `asc` or `desc`; an unknown `sort_by` returns 400 listing the allowed fields |

and returns:

```json
{ "items": [ ... ], "total": 100, "page": 1, "page_size": 20, "pages": 5 }
```

Filters are per-resource and documented in Swagger. Enum filters are repeatable
(`?type=2BHK&type=3BHK` means "2BHK or 3BHK"). Text filters (`name`, `location`,
`q`, ...) are case-insensitive "contains".

### Automatic status side effects

* `POST /site-visits` moves the lead `NEW -> CONTACTED`
* cancel (or `PATCH status=CANCELLED`) moves the lead to `SITE_VISIT_CANCELLED`
* complete (or `PATCH status=COMPLETED`) moves the lead to `SITE_VISIT_DONE`

### Examples

```bash
curl "http://localhost:8000/properties?location=Whitefield&type=2BHK&price_max=12000000&sort_by=price&sort_order=asc&page_size=3"
```

```bash
curl -X POST http://localhost:8000/leads -H "Content-Type: application/json" -d "{\"name\":\"Ananya\",\"phone_number\":\"+919900112233\",\"notes\":\"2BHK, Whitefield, under 1.2cr\"}"
```

```bash
curl "http://localhost:8000/broker-agents/available?date=2026-08-14T10:30:00Z&slot_minutes=60"
```

A lead-funnel count per stage needs no special endpoint - ask for one row and
read `total`:

```bash
curl "http://localhost:8000/leads?status=NEW&page_size=1"
```

## Maintenance

| Task | Command |
| --- | --- |
| Install / update the env | `uv sync` |
| Add a dependency | `uv add <package>` (updates `pyproject.toml` + `uv.lock`) |
| Regenerate `db/seed.sql` | `uv run python db/generate_seed.py` |
| Re-apply the seed | `uv run python -m app.seed --force` |
| Regenerate `openapi.json` | `uv run python scripts/export_openapi.py` |
| New migration | `uv run alembic revision --autogenerate -m "..."` then `uv run alembic upgrade head` |
| Wipe the database | `docker compose down -v && docker compose up -d postgres` |

## Layout

```
app/
  main.py              app factory, CORS, router wiring
  core/config.py       env settings
  db/                  Base + async engine/session
  models/              SQLAlchemy models and enums
  schemas/             Pydantic request/response models
  api/deps.py          Pagination / Sorting deps, paginate(), get_or_404(), as_utc()
  api/routers/         one router per resource
  seed.py              applies db/seed.sql once
alembic/               migration env + versions/0001_initial_schema.py
db/                    generate_seed.py -> seed.sql
scripts/               export_openapi.py
pyproject.toml         dependencies (uv)
uv.lock                pinned resolution - commit it, do not hand-edit
.python-version        3.13, used by uv
```
