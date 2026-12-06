from django.contrib import admin

from positions.models import Position


# Register your models here.
@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):

    list_display = (
        'instrument',
        'portfolio',
        'side',
        'entry_price',
        'current_price',
        'quantity',
        'unrealized_pnl',
        'opened_at',
    )

    list_filter = (
        'side',
        'instrument__instrument_type',
        'opened_at',
    )

    search_fields = (
        'instrument__symbol',
        'portfolio__name',
    )

    readonly_fields = (
        'opened_at',
        'updated_at',
    )
