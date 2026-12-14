#!/usr/bin/env sh
set -e
python -c "from app import meta, engine; meta.create_all(engine)"
exec gunicorn --bind 0.0.0.0:5000 --workers 2 app:create_app()
