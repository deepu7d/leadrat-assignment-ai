"""Applies db/seed.sql once.

    python -m app.seed          # skips if properties already exist
    python -m app.seed --force  # runs the SQL anyway (it is ON CONFLICT DO NOTHING)

Run it after `alembic upgrade head`; the Docker entrypoint already does both.
"""
import asyncio
import sys
from pathlib import Path

from sqlalchemy import text

from app.db.session import engine

SEED_FILE = Path(__file__).resolve().parent.parent / "db" / "seed.sql"


def _statements(sql: str) -> list[str]:
    # seed.sql is generated and contains no semicolons inside string literals.
    return [chunk.strip() for chunk in sql.split(";") if chunk.strip()]


async def run(force: bool = False) -> None:
    sql = SEED_FILE.read_text(encoding="utf-8")
    try:
        async with engine.begin() as conn:
            existing = (await conn.execute(text("SELECT count(*) FROM properties"))).scalar_one()
            if existing and not force:
                print(f"[seed] {existing} properties already present, skipping")
                return
            for statement in _statements(sql):
                await conn.exec_driver_sql(statement)

            properties = (
                await conn.execute(text("SELECT count(*) FROM properties"))
            ).scalar_one()
            brokers = (
                await conn.execute(text("SELECT count(*) FROM broker_agents"))
            ).scalar_one()
        print(f"[seed] done: {properties} properties, {brokers} broker agents")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(run(force="--force" in sys.argv))
