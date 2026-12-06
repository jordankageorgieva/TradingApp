from django.contrib import admin

from portfolios.models import Portfolio


# Register your models here.
@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'user',
        'initial_balance',
        'current_balance',
        'currency',
        'is_active',
    )

    list_filter = ('is_active', 'currency', 'initial_balance')

    search_fields = ('name', 'user__username', 'user__email')