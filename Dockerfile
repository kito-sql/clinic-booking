# One image for development and production. Production installs requirements.txt only.
FROM python:3.13-slim-bookworm AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# gettext: compiles translations. Backups use pg_dump from the database image, so versions always match.
RUN apt-get update \
    && apt-get install -y --no-install-recommends gettext \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ARG REQUIREMENTS=requirements.txt
COPY requirements.txt requirements-dev.txt ./
# pip is not needed at run time, and its bundled packages show up in security scans.
RUN pip install -r ${REQUIREMENTS} && pip uninstall -y pip

RUN useradd --create-home --uid 1000 app
COPY --chown=app:app . .
USER app

EXPOSE 8000
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]

# Reverse proxy with the static files inside (target "web", used by deploy/compose.prod.yml).
FROM base AS static
USER root
RUN DJANGO_SECRET_KEY=build-only python manage.py collectstatic --noinput

FROM caddy:2.11-alpine AS web
COPY deploy/Caddyfile /etc/caddy/Caddyfile
COPY --from=static /app/staticfiles /srv/static

# Default target.
FROM base AS app
