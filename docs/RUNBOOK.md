# Runbook

How to run the clinic app on a server. Run every command from the project folder.

To shorten the commands, type this once per session:

```bash
alias prod='docker compose -f deploy/compose.prod.yml'
```

## What runs

| Service | Job |
|---|---|
| `web` | Caddy: HTTPS, certificates, static files. The only service reachable from outside |
| `app` | The website and staff dashboard |
| `dispatcher` | Sends due SMS every minute |
| `db` | PostgreSQL. Its data is in the Docker volume `clinic-prod_dbdata` |
| `migrate` | Updates the database structure at each start, then stops. `Exited (0)` is normal |

## First deployment

You need a Linux server with Docker, ports 80 and 443 open, and a domain name pointing to the server.

1. Get the code and create the settings file:
   ```bash
   git clone https://github.com/kito-sql/clinic-booking.git && cd clinic-booking
   cp deploy/.env.example deploy/.env && chmod 600 deploy/.env
   ```
2. Edit `deploy/.env`: replace `rdv.example.tn` everywhere, and fill in the two secrets with `openssl rand -hex 32`.
3. Start it:
   ```bash
   prod up -d --build --wait
   ```
4. Create your admin account: `prod run --rm app python manage.py createsuperuser`
5. Open `https://<your domain>/healthz`. Expect `"database": "ok"`, and `"dispatcher": "ok"` after a minute.
6. Set up the daily backup below.

**Demo server:** keep `SMS_BACKEND=console` and never enter real patient data. `deploy/seed_demo.sh` fills an empty
database with fake data and prints new staff passwords once. Share the demo only with people you trust with those
accounts: they can edit the data.

## Monitoring

Point an uptime service at `https://<your domain>/healthz`. Alert when:
- the page does not answer with status 200, or
- its text contains `stale`: the SMS dispatcher has stopped, although the website still works.

## Updating

Once a month, and quickly after a Django security release. CI fails when a dependency has a known vulnerability.

1. On a branch, update the versions in `requirements.txt` and merge once CI is green.
2. On the server:
   ```bash
   deploy/backup.sh
   git rev-parse HEAD          # note this: it is the version to go back to
   git pull
   prod build --pull && prod up -d --wait
   ```
3. Check `/healthz` and sign in to the dashboard.

Never change the PostgreSQL major version (`postgres:17`) this way: it needs a dump and a restore.

## Rolling back

```bash
git checkout <the version you noted>
prod up -d --build --wait
```

If the update changed the database structure, the old version may not work with the new database. In that case also
restore the backup taken before the update. Anything entered since then is lost.

## Backups

`deploy/backup.sh` writes to `backups/` and deletes files older than 14 days (`KEEP_DAYS` changes that).
Run it every night with `crontab -e`:

```
0 2 * * * cd /path/to/clinic-booking && deploy/backup.sh >> backups/backup.log 2>&1
```

**Keep a copy on another machine.** If the server's disk fails, backups on the same disk are lost too. The files hold
patient names and phone numbers, so encrypt the copy, for example with `age -r <your public key>`.

**Test it monthly:** `deploy/restore_drill.sh` loads the newest backup into a temporary database, compares it with the
live one and prints the time taken. It never changes the live database. Expect `RESTORE DRILL PASSED`.

## Restoring for real

This **replaces the live database**. Run the drill on the chosen file first.

```bash
deploy/restore_drill.sh backups/clinic-<date>.dump
prod stop web app dispatcher
deploy/backup.sh               # keep the current state, even if it is damaged
prod exec -T db sh -c 'dropdb -U "$POSTGRES_USER" "$POSTGRES_DB" && createdb -U "$POSTGRES_USER" "$POSTGRES_DB"'
prod exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner --exit-on-error' < backups/clinic-<date>.dump
```

**Before restarting, think about SMS.** Reminders sent after the backup was taken are marked "waiting" again in the
restored data, so patients could get them twice. Cancel the ones already due:

```bash
prod run --rm -T app python manage.py shell -v 0 <<'PY'
from django.utils import timezone
from messaging.models import OutboundMessage as M
print(M.objects.filter(status="pending", scheduled_for__lte=timezone.now()).update(status="cancelled"), "cancelled")
PY
prod up -d --wait
```

## SMS stopped sending

1. Open `/healthz`. If `dispatcher` is `stale` or `never_run`: `prod ps dispatcher`, then `prod logs --tail 50 dispatcher`.
2. Restart it: `prod restart dispatcher`. This is safe: each message is claimed before it is sent.
3. Dispatcher fine, but nothing arrives? Look at *Outgoing messages* in the dashboard:
   - **failed**: the gateway refused it. Read the error, then check your SMS credit and the `SMS_HTTP_*` settings.
   - **unknown**: the gateway may have sent it. Never resend before asking the patient.
   - **waiting**: normal outside 08:00 to 20:00 (clinic settings).
4. Check that `SMS_BACKEND=http` in `deploy/.env`. With `console`, nothing is really sent.

## Other problems

| Problem | What to do |
|---|---|
| The site is down | `prod ps`, then `prod logs --tail 50 app web` |
| The browser warns about the certificate | The domain must point to this server and port 80 must be open. See `prod logs web` |
| "Bad Request (400)" | The domain is missing from `DJANGO_ALLOWED_HOSTS` |
| The disk is full | `docker image prune` removes old images. Never run `prod down -v`: **it deletes the database** |
| A staff member forgot their password | `prod run --rm app python manage.py changepassword <username>` |

## Privacy

- The database and backups hold names, mobile numbers and appointment times. No medical information.
- Phone numbers are masked in the logs, and web access logs are off because they would record patient links.
- `deploy/.env` holds every secret. It is never committed. If it leaks, change all the values in it.
