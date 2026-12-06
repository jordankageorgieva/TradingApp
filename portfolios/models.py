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

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        db_table = 'portfolio_portfolio'

    def __str__(self):
        return f'{self.name} - {self.user}'
