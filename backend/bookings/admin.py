from django.contrib import admin

from .models import Event, Seat


class SeatInline(admin.TabularInline):
    model = Seat
    fields = ["row", "number"]
    readonly_fields = ["row", "number"]
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ["name", "starts_at"]
    inlines = [SeatInline]


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ["label", "event", "row", "number"]
    list_filter = ["event"]
    list_select_related = ["event"]
