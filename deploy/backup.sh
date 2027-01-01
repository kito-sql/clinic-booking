#!/usr/bin/env bash
# Back up the production database, then delete backups older than KEEP_DAYS (default 14).
# The files contain patient names and phone numbers: keep them private and encrypt any copy sent elsewhere.
set -euo pipefail
cd "$(dirname "$0")"
umask 077

KEEP_DAYS=${KEEP_DAYS:-14}
BACKUP_DIR=${BACKUP_DIR:-../backups}
mkdir -p "$BACKUP_DIR"
file="$BACKUP_DIR/clinic-$(date -u +%Y%m%dT%H%M%SZ).dump"
trap 'rm -f "$file.partial"' EXIT

docker compose -f compose.prod.yml exec -T db sh -c 'pg_dump --format=custom -U "$POSTGRES_USER" "$POSTGRES_DB"' > "$file.partial"
# A readable table of contents proves that the archive is not cut short at the start.
docker compose -f compose.prod.yml exec -T db pg_restore --list < "$file.partial" > /dev/null
mv "$file.partial" "$file"
echo "Backup written: $file ($(du -h "$file" | cut -f1))"

# Runs only after a successful backup, so a broken backup never removes the good ones.
find "$BACKUP_DIR" -maxdepth 1 -name 'clinic-*.dump' -mtime "+$KEEP_DAYS" -print -delete
