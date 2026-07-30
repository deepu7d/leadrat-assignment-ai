#!/bin/sh
set -e

if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
  echo "[entrypoint] running alembic migrations"
  alembic upgrade head
fi

if [ "${RUN_SEED:-true}" = "true" ]; then
  echo "[entrypoint] seeding database (no-op if already seeded)"
  python -m app.seed
fi

echo "[entrypoint] starting: $*"
exec "$@"
