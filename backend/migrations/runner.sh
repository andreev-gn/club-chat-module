#!/usr/bin/env sh
set -e

for f in /app/migrations/*.sql; do
  echo "Applying $f"
  psql "$DATABASE_URL_RAW" -f "$f"
done
