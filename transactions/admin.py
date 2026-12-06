from django.contrib import admin

from transactions.models import Transaction


# Register your models here.
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):

    list_display = (
        'portfolio',
        'transaction_type',
        'amount',
        'transaction_date',
    )

    list_filter = (
        'transaction_type',
        'transaction_date',
    )

    search_fields = (
        'portfolio__name',
        'description',
    )

    readonly_fields = ('created_at',)

    date_hierarchy = 'transaction_date'
