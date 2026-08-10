#!/bin/sh
set -e

echo "Waiting for database..."
python <<'PY'
import os, time
import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()
from django.db import connection
from django.db.utils import OperationalError

for i in range(60):
    try:
        connection.ensure_connection()
        print("Database is ready.")
        break
    except OperationalError:
        time.sleep(1)
else:
    raise SystemExit("Database not available")
PY

python manage.py migrate --noinput
python manage.py seed_artists
python manage.py collectstatic --noinput
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 2
