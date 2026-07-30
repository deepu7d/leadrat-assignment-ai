"""Dumps the OpenAPI spec to crm-service/openapi.json.

    python scripts/export_openapi.py
    docker compose exec crm-service python scripts/export_openapi.py

Importing the app does not touch the database, so this works without Postgres running.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.main import app  # noqa: E402  (needs ROOT on sys.path first)

OUT = ROOT / "openapi.json"


def main() -> None:
    OUT.write_text(json.dumps(app.openapi(), indent=2, sort_keys=False), encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
