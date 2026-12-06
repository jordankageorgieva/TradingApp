from django.db import models

# Create your models here.
class Position(models.Model):

    class PositionSide(models.TextChoices):
        BUY = 'BUY', 'Buy'
        SELL = 'SELL', 'Sell'

    portfolio = models.ForeignKey(
        'portfolios.Portfolio',
        on_delete=models.CASCADE,
        related_name='positions'
    )

    instrument = models.ForeignKey(
        'instruments.Instrument',
        on_delete=models.PROTECT,
        related_name='positions'
    )

    side = models.CharField(
        max_length=4,
        choices=PositionSide.choices
    )

    entry_price = models.DecimalField(
        max_digits=14,
        decimal_places=5
    )

    current_price = models.DecimalField(
        max_digits=14,
        decimal_places=5,
        null=True,
        blank=True
    )

    quantity = models.DecimalField(
        max_digits=14,
        decimal_places=4
    )

    unrealized_pnl = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    opened_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-opened_at']

    def __str__(self):
        return f'{self.instrument.symbol} - {self.side}'
