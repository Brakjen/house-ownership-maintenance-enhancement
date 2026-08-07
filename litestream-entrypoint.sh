#!/bin/sh
# Container entrypoint: restore the database from object storage on first boot,
# then run the app under Litestream so all writes are continuously replicated
# (US5, FR-020..FR-023).
set -e

: "${HOME_DB_PATH:=/data/home.db}"

if [ ! -f "$HOME_DB_PATH" ]; then
  echo "No local database found; attempting restore from replica..."
  litestream restore -if-replica-exists "$HOME_DB_PATH" || true
fi

exec litestream replicate -exec "uvicorn home.app:app --host 0.0.0.0 --port 8080"
