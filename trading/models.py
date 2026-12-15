from django.db import models
from django.utils import timezone


# Create your models here.
class Trade(models.Model):

    class TradeSide(models.TextChoices):
        BUY = 'BUY', 'Buy'
        SELL = 'SELL', 'Sell'

    class TradeStatus(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        CLOSED = 'CLOSED', 'Closed'

    portfolio = models.ForeignKey(
        'portfolios.Portfolio',
        on_delete=models.CASCADE,
        related_name='trades'
    )

    instrument = models.ForeignKey(
        'instruments.Instrument',
        on_delete=models.PROTECT,
        related_name='trades'
    )

    side = models.CharField(
        max_length=4,
        choices=TradeSide.choices
    )

    entry_price = models.DecimalField(
        max_digits=14,
        decimal_places=5
    )

    exit_price = models.DecimalField(
        max_digits=14,
        decimal_places=5,
        null=True,
        blank=True
    )

    stop_loss = models.DecimalField(
        max_digits=14,
        decimal_places=5,
        null=True,
        blank=True
    )

    take_profit = models.DecimalField(
        max_digits=14,
        decimal_places=5,
        null=True,
        blank=True
    )

    quantity = models.DecimalField(
        max_digits=14,
        decimal_places=4
    )

    planned_risk = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True
    )

    profit_loss = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=10,
        choices=TradeStatus.choices,
        default=TradeStatus.OPEN
    )

    opened_at = models.DateTimeField(auto_now_add=True)

    closed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-opened_at']

    def __str__(self):
        return f'{self.instrument.symbol} - {self.side}'

    def close(self, exit_price):
        if self.status == self.TradeStatus.CLOSED:
            raise ValueError('Trade is already closed.')

        if exit_price <= 0:
            raise ValueError('Exit price must be greater than zero.')

        if self.side == self.TradeSide.BUY:
            result = (exit_price - self.entry_price) * self.quantity
            self.profit_loss = round(result, 2)

        else:  # SELL
            result = (self.entry_price - exit_price) * self.quantity
            self.profit_loss = round(result, 2)

        self.exit_price = exit_price
        self.status = self.TradeStatus.CLOSED
        self.closed_at = timezone.now()

        self.save()
