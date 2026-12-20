#!/bin/sh
# Starts the backend: apply migrations, load demo data if asked, run the server.
set -e

python manage.py migrate --noinput

if [ "$SEED_DEMO_DATA" = "true" ]; then
    python manage.py seed
fi

exec python manage.py runserver 0.0.0.0:8000