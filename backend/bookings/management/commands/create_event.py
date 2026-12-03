import string
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from bookings.models import Event, Seat

ROW_LABELS = string.ascii_uppercase


class Command(BaseCommand):
    help = "Create an event with rows A, B, ... and N seats per row. Safe to re-run for the same name."

    def add_arguments(self, parser):
        parser.add_argument("--name", required=True)
        parser.add_argument("--rows", type=int, default=3)
        parser.add_argument("--seats-per-row", type=int, default=10)

    def handle(self, *args, name, rows, seats_per_row, **options):
        if not 1 <= rows <= len(ROW_LABELS):
            raise CommandError(f"--rows must be between 1 and {len(ROW_LABELS)}")
        if seats_per_row < 1:
            raise CommandError("--seats-per-row must be at least 1")

        with transaction.atomic():
            event, created = Event.objects.get_or_create(
                name=name, defaults={"starts_at": timezone.now() + timedelta(days=30)}
            )
            before = event.seats.count()
            # ignore_conflicts + the (event, row, number) unique constraint makes re-runs skip existing seats.
            Seat.objects.bulk_create(
                [
                    Seat(event=event, row=row, number=number)
                    for row in ROW_LABELS[:rows]
                    for number in range(1, seats_per_row + 1)
                ],
                ignore_conflicts=True,
            )
            added = event.seats.count() - before

        verb = "Created" if created else "Found existing"
        self.stdout.write(
            self.style.SUCCESS(f"{verb} event '{event}' (id={event.pk}); added {added} seats, total {before + added}.")
        )
