#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate --noinput
if [ "${BOOTSTRAP_ADMIN:-}" = "1" ]; then python bootstrap_admin.py; fi
