
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from rest_framework import serializers

from transactions.models import Transaction
from portfolios.models import Portfolio


class TransactionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Transaction
        fields = '__all__'


class TransactionCreateSerializer(serializers.ModelSerializer):

    transaction_date = serializers.DateTimeField(required=False)

    class Meta:
        model = Transaction
        fields = [
            'portfolio',
            'transaction_type',
            'amount',
            'description',
            'transaction_date',
        ]

    def validate_portfolio(self, value):
        user = self.context['request'].user
        is_admin = user.groups.filter(name='Admin').exists()

        if not is_admin and value.user != user:
            raise serializers.ValidationError(
                'You can only create transactions in your own portfolios.'
            )

        if not value.is_active:
            raise serializers.ValidationError(
                'Cannot create transactions in an inactive portfolio.'
            )

        return value

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Amount must be greater than zero.'
            )
        return value

    def create(self, validated_data):
        with transaction.atomic():
            portfolio = Portfolio.objects.select_for_update().get(
                pk=validated_data['portfolio'].pk
            )

            if not portfolio.is_active:
                raise serializers.ValidationError({
                    'portfolio': 'Portfolio is inactive.'
                })

            amount = validated_data['amount']
            transaction_type = validated_data['transaction_type']

            if transaction_type == Transaction.TransactionType.DEPOSIT:
                portfolio.current_balance += amount

            elif transaction_type == Transaction.TransactionType.WITHDRAWAL:
                if amount > portfolio.current_balance:
                    raise serializers.ValidationError({
                        'amount': 'Insufficient portfolio balance.'
                    })

                portfolio.current_balance -= amount

            portfolio.save(update_fields=[
                'current_balance',
                'updated_at',
            ])

            validated_data['portfolio'] = portfolio

            if not validated_data.get('transaction_date'):
                validated_data['transaction_date'] = timezone.now()

            return Transaction.objects.create(**validated_data)
