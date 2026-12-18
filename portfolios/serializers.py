from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from portfolios.models import Portfolio
from portfolios.services import get_portfolio_summary
from positions.serializers import PositionSerializer
from trading.serializers import TradeSerializer
from transactions.serializers import TransactionSerializer


class PortfolioSummarySerializer(serializers.Serializer):
    initial_balance = serializers.DecimalField(
        max_digits=15, decimal_places=2
    )
    deposits = serializers.DecimalField(
        max_digits=15, decimal_places=2
    )
    withdrawals = serializers.DecimalField(
        max_digits=15, decimal_places=2
    )
    realized_pnl = serializers.DecimalField(
        max_digits=15, decimal_places=2
    )
    unrealized_pnl = serializers.DecimalField(
        max_digits=10, decimal_places=2
    )
    balance = serializers.DecimalField(
        max_digits=10, decimal_places=2
    )
    equity = serializers.DecimalField(
        max_digits=10, decimal_places=2
    )

class PortfolioListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Portfolio
        fields = [
            'id',
            'name',
            'initial_balance',
            'current_balance',
            'currency',
            'is_active',
            'created_at',
        ]
        read_only_fields = fields

class PortfolioSerializer(serializers.ModelSerializer):

    trades = TradeSerializer(
        many=True,
        read_only=True
    )
    positions = PositionSerializer(
        many=True,
        read_only=True
    )
    transactions = TransactionSerializer(
        many=True,
        read_only=True
    )

    summary = serializers.SerializerMethodField()

    class Meta:
        model = Portfolio
        fields = '__all__'

    @extend_schema_field(OpenApiTypes.OBJECT)
    def get_summary(self, obj):
        return get_portfolio_summary(obj)

class PortfolioPerformanceSerializer(serializers.Serializer):
    initial_balance = serializers.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    deposits = serializers.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    withdrawals = serializers.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    realized_pnl = serializers.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    unrealized_pnl = serializers.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    balance = serializers.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    equity = serializers.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    total_return_percent = serializers.DecimalField(
        max_digits=10,
        decimal_places=2
    )

class PortfolioCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Portfolio
        fields = [
            'name',
            'initial_balance',
            'currency',
        ]

    def validate_initial_balance(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Initial balance must be greater than zero.'
            )
        return value

    def create(self, validated_data):
        validated_data['current_balance'] = validated_data['initial_balance']
        validated_data['user'] = self.context['request'].user

        return super().create(validated_data)


class PortfolioUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Portfolio
        fields = [
            'name',
            'currency',
            'is_active',
        ]