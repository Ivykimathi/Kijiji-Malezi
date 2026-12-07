from django.core.management.base import BaseCommand

from mama_share.services.listings import expire_overdue_listings


class Command(BaseCommand):
    help = "Mark overdue Mama Share listings as expired (run on a schedule, e.g. cron)."

    def handle(self, *args, **options):
        count = expire_overdue_listings()
        self.stdout.write(f"Expired {count} listing(s).")
