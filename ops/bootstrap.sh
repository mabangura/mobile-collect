#!/usr/bin/env bash
set -euo pipefail
THIS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$THIS_DIR/.env" ] || cp "$THIS_DIR/.env.example" "$THIS_DIR/.env"
docker compose -f "$THIS_DIR/docker-compose.yml" build
docker compose -f "$THIS_DIR/docker-compose.yml" up -d
echo "Open http://localhost:8080"
