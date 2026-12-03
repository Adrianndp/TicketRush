from django.db import models


class Event(models.Model):
    name = models.CharField(max_length=200)
    starts_at = models.DateTimeField()

    def __str__(self):
        return self.name


class Seat(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="seats")
    row = models.CharField(max_length=3)
    number = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["row", "number"]
        constraints = [
            models.UniqueConstraint(
                fields=["event", "row", "number"], name="unique_seat_per_event"
            ),
        ]

    @property
    def label(self):
        return f"{self.row}{self.number}"

    def __str__(self):
        return f"{self.event} {self.label}"
