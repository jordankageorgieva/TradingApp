from django.contrib import admin

from trading.models import Trade


# Register your models here.
@admin.register(Trade)
class TradeAdmin(admin.ModelAdmin):

    list_display = (
        'instrument',
        'portfolio',
        'side',
        'entry_price',
        'exit_price',
        'quantity',
        'profit_loss',
        'status',
        'opened_at',
        'closed_at',
    )

    list_filter = (
        'side',
        'status',
        'instrument__instrument_type',
        'opened_at',
    )

    search_fields = (
        'instrument__symbol',
        'instrument__name',
        'portfolio__name',
    )

    readonly_fields = (
        'opened_at',
        'created_at',
        'updated_at',
    )

    ordering = ('-opened_at',)

    date_hierarchy = 'opened_at'
