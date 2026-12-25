#!/bin/sh
# Everything that must be green before a new version goes out: lint, server tests, TypeScript, build. Stops at the first failure.
set -e
cd "$(dirname "$0")/.."
docker compose build -q web
docker compose up -d postgres redis
docker compose run --rm --no-deps -e TEST_MODE=true -e AI_PROVIDER=demo web sh -c "ruff check . && python manage.py makemigrations --check --dry-run && pytest -q"
cd miniapp
[ -d node_modules ] || npm ci --no-audit --no-fund
npx tsc -b
npx vite build --outDir "$(mktemp -d)" --emptyOutDir --logLevel warn
echo "Hammasi joyida"
