#!/bin/sh
# Runs a command in the backend container with the code from this folder: ./dev.sh pytest -q
cd "$(dirname "$0")/.." && exec docker compose run --rm --no-deps -v "$PWD/backend:/srv/backend" web "$@"
