#!/usr/bin/env bash
# Runflare single-process start: Gunicorn + Celery (default + notify).
# Start Command:
#   bash /app/bin/runflare-start.sh
#
# Emails go to queue "notify". Without this worker they sit in Redis forever.
set -euo pipefail

if [ -f /root/.bashrc ]; then
  # shellcheck disable=SC1091
  source /root/.bashrc
fi

export EMBED_CELERY_WORKER=1
export CELERY_EMBED_QUEUES="${CELERY_EMBED_QUEUES:-default,notify}"
export CELERY_EMBED_CONCURRENCY="${CELERY_EMBED_CONCURRENCY:-2}"
export WORKER_NAME="${WORKER_NAME:-main}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec bash "${ROOT}/bin/railway-start.sh"
