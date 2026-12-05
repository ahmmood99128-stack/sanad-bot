#!/usr/bin/env bash
# تشغيل محلي بأمر واحد: ./run.sh
set -euo pipefail
cd "$(dirname "$0")"

if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi

if [ -z "${BOT_TOKEN:-}" ]; then
  echo "BOT_TOKEN مش موجود. حطه في .env أو: BOT_TOKEN=... ./run.sh" >&2
  exit 2
fi

python3 -m pip install --quiet -r requirements.txt
exec python3 bot.py
