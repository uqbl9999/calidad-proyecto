#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [ -z "${DATABASE_URL:-}" ]; then
  if ! docker info >/dev/null 2>&1; then
    echo "Abre Docker Desktop, espera a que esté listo y vuelve a ejecutar ./iniciar.sh." >&2
    exit 1
  fi
  docker compose up -d --wait
fi

if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install -r requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/python -m flask --app backend.app db-upgrade
.venv/bin/python -m flask --app backend.app seed
exec .venv/bin/python -m flask --app backend.app run --host 127.0.0.1 --port 5050
