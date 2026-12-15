from django.contrib.auth import get_user_model
from django.db import models

UserModel = get_user_model()

# Create your models here.
class Portfolio(models.Model):

    name = models.CharField(max_length=100)

    initial_balance = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    current_balance = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    currency = models.CharField(
        max_length=3,
        default='USD'
    )

    is_active = models.BooleanField(default=True)

    user = models.ForeignKey(
        to=UserModel,
        on_delete=models.CASCADE,
        related_name='portfolios'
    )

    instruments = models.ManyToManyField(
        'instruments.Instrument',
        related_name='portfolios',
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        db_table = 'portfolio_portfolio'

    def __str__(self):
        return f'{self.name} - {self.user}'


class PortfolioSnapshot(models.Model):

    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
        related_name='snapshots'
    )

    snapshot_date = models.DateField()

    initial_balance = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    deposits = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    withdrawals = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    realized_pnl = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    unrealized_pnl = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    balance = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    equity = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-snapshot_date']
        constraints = [
            models.UniqueConstraint(
                fields=['portfolio', 'snapshot_date'],
                name='unique_portfolio_snapshot_per_day'
            )
        ]

    def __str__(self):
        return f'{self.portfolio.name} - {self.snapshot_date}'

