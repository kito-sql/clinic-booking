#!/usr/bin/env bash
# DEMO SERVERS ONLY: fill an empty database with fake data and give the staff accounts random passwords.
set -euo pipefail
cd "$(dirname "$0")"
compose="docker compose -f compose.prod.yml"

if [ "$($compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Atc "SELECT count(*) FROM patients_patient"')" != 0 ]; then
  echo "Refusing: this database already has patients."; exit 1
fi

# A temporary development image: Faker is never installed in the production image.
docker build -q --target app --build-arg REQUIREMENTS=requirements-dev.txt -t clinic-booking:demo-seed .. > /dev/null
trap 'docker rmi clinic-booking:demo-seed > /dev/null 2>&1 || true' EXIT
# One transaction: the development passwords never become usable on a public site.
docker run --rm -i --network clinic-prod_default --env-file .env -e POSTGRES_HOST=db clinic-booking:demo-seed \
  python manage.py shell -v 0 <<'PY'
import io, secrets
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import transaction

with transaction.atomic():
    call_command("seed_fake_data", force=True, stdout=io.StringIO())
    for name in ("reception", "manager"):
        user = get_user_model().objects.get(username=name)
        password = secrets.token_urlsafe(12)
        user.set_password(password)
        user.save()
        print(f"{name}: {password}")

PY
echo "Write these passwords down: they are not shown again."
