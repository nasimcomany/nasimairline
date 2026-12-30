#!/usr/bin/env bash
# Start Gunicorn for Railway. Runs migrations first.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# Persistent volume if set; otherwise writable path inside the container
export MEDIA_ROOT="${MEDIA_ROOT:-/app/media}"
mkdir -p \
  "$MEDIA_ROOT/blog/articles" \
  "$MEDIA_ROOT/blog/uploads" \
  "$MEDIA_ROOT/homepage_sections" \
  "$MEDIA_ROOT/hero_slider"
echo "==> MEDIA_ROOT=$MEDIA_ROOT"

echo "==> Running migrations"
python manage.py migrate --noinput

echo "==> Seeding homepage defaults (Special Services + Experience/FAQ/Popular Routes brand images)"
python manage.py populate_site_defaults || true

case "${EMBED_CELERY_WORKER:-0}" in
  1|true|TRUE|yes|YES) embed=1 ;;
  *) embed=0 ;;
esac
if [ "${embed}" = "1" ]; then
  QUEUE="${CELERY_EMBED_QUEUES:-default,notify}"
  CONCURRENCY="${CELERY_EMBED_CONCURRENCY:-2}"
  WORKER_NAME="${WORKER_NAME:-web-embed}"
  echo "==> Embedding Celery worker queues=${QUEUE} concurrency=${CONCURRENCY}"
  # nohup + disown: exec gunicorn replaces this shell; worker must keep running
  QUEUE="${QUEUE}" CONCURRENCY="${CONCURRENCY}" WORKER_NAME="${WORKER_NAME}" \
    nohup bash "${ROOT}/bin/celery-worker.sh" >/proc/1/fd/1 2>/proc/1/fd/2 &
  disown || true
fi

echo "==> Starting gunicorn (config=gunicorn.conf.py)"
exec gunicorn nasim.wsgi:application -c gunicorn.conf.py
