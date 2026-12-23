#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if [ ! -x ".venv/bin/python" ]; then
  if command -v python3.12 >/dev/null 2>&1; then
    python3.12 -m venv .venv
  elif command -v python3 >/dev/null 2>&1; then
    python3 -m venv .venv
  else
    python -m venv .venv
  fi
fi

if ! .venv/bin/python -c 'import sys; sys.exit(sys.version_info < (3, 11, 5))'; then
  echo 'ErgoDocs requires Python 3.11.5 or later. Recreate .venv with Python 3.12 as described in README.md.' >&2
  exit 1
fi

PIP_CACHE_DIR="${PIP_CACHE_DIR:-$PWD/.venv/pip-cache}" \
  ".venv/bin/python" -m pip install --quiet --disable-pip-version-check -r requirements.txt

if [ -f ".env" ]; then
  set -a
  source ".env"
  set +a
fi

exec ".venv/bin/python" -m mkdocs serve "$@"
