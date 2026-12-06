from django.contrib import admin

# Register your models here.
from django.contrib import admin
from instruments.models import Instrument


@admin.register(Instrument)
class InstrumentAdmin(admin.ModelAdmin):
    list_display = (
        'symbol',
        'name',
        'instrument_type',
        'is_active',
    )

    list_filter = ('instrument_type', 'is_active')

    search_fields = ('symbol', 'name')
