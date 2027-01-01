"""
Send due SMS reminders.

Keep it running in a loop (the "dispatcher" service, in development and production):
    python manage.py dispatch_messages --loop 60
Or run one pass by hand:
    python manage.py dispatch_messages
"""

import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from messaging.dispatcher import dispatch


class Command(BaseCommand):
    help = "Send due messages from the outbox (safe to run repeatedly or concurrently)."

    def add_arguments(self, parser):
        parser.add_argument("--loop", type=int, default=0, metavar="SECONDS",
                            help="Keep running, one pass every SECONDS.")

    def handle(self, *args, **options):
        while True:
            stats = dispatch()
            if stats.locked_out:
                self.stdout.write("Another dispatcher is running; nothing done.")
            else:
                self.stdout.write(
                    f"sent={stats.sent} retrying={stats.retrying} failed={stats.failed} unknown={stats.unknown} "
                    f"cancelled={stats.cancelled} deferred={stats.deferred}"
                )
            if not options["loop"]:
                return
            close_old_connections()
            time.sleep(options["loop"])
