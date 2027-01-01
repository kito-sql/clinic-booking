#!/usr/bin/env bash
# Prove that a backup can be restored: load it into a temporary database, compare it with the live one,
# and report the time. The live database is only read.
# Usage: deploy/restore_drill.sh [file.dump]   (default: the newest backup)
set -euo pipefail
cd "$(dirname "$0")"

BACKUP_DIR=${BACKUP_DIR:-../backups}
file=${1:-$(ls -1 "$BACKUP_DIR"/clinic-*.dump 2>/dev/null | tail -n 1)}
[ -n "$file" ] && [ -f "$file" ] || { echo "No backup found in $BACKUP_DIR"; exit 1; }

name="clinic-restore-drill-$$"
trap 'docker rm -f -v "$name" > /dev/null 2>&1 || true' EXIT
docker run -d --name "$name" --network none -e POSTGRES_HOST_AUTH_METHOD=trust postgres:17-bookworm > /dev/null
for _ in $(seq 60); do
  docker exec "$name" pg_isready -q -h 127.0.0.1 -U postgres && break
  sleep 1
done
docker exec "$name" createdb -h 127.0.0.1 -U postgres drill

echo "Restoring $file ($(du -h "$file" | cut -f1))"
start=$(date +%s)
docker exec -i "$name" pg_restore -h 127.0.0.1 -U postgres -d drill --no-owner --no-privileges --exit-on-error < "$file"
echo "Restored in $(( $(date +%s) - start )) s"

restored() { docker exec "$name" psql -h 127.0.0.1 -U postgres -d drill -Atc "$1"; }
live() { docker compose -f compose.prod.yml exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Atc "$1"' _ "$1"; }

failed=0
printf '%-32s %10s %10s\n' table live restored
for table in django_migrations core_user patients_patient scheduling_provider scheduling_appointment messaging_outboundmessage audit_auditevent; do
  a=$(live "SELECT count(*) FROM $table"); b=$(restored "SELECT count(*) FROM $table")
  note=""
  # The live database may have gained rows since the backup, but an empty copy is always wrong.
  if [ "$a" -gt 0 ] && [ "$b" -eq 0 ]; then note="  MISSING"; failed=1; fi
  printf '%-32s %10s %10s%s\n' "$table" "$a" "$b" "$note"
done

guard=$(restored "SELECT count(*) FROM pg_constraint WHERE conname = 'appt_no_overlap_per_provider'")
[ "$guard" = 1 ] || { echo "The double-booking guard is missing"; failed=1; }

[ "$failed" = 0 ] && echo "RESTORE DRILL PASSED" || { echo "RESTORE DRILL FAILED"; exit 1; }
