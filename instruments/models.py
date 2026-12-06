from django.db import models

# Create your models here.


from django.db import models


class Instrument(models.Model):

    class InstrumentType(models.TextChoices):
        FOREX = 'FOREX', 'Forex'
        COMMODITY = 'COMMODITY', 'Commodity'
        BOND = 'BOND', 'Bond'
        INDEX = 'INDEX', 'Index'

    symbol = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(max_length=100)

    instrument_type = models.CharField(
        max_length=20,
        choices=InstrumentType.choices
    )

    required_margin = models.DecimalField(
        max_digits=12,
        decimal_places=4,
    )

    price_precision = models.PositiveSmallIntegerField(default=5)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['symbol']

    def __str__(self):
        return self.symbol

