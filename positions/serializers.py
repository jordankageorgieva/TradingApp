from decimal import Decimal

from rest_framework import serializers

from instruments.serializers import InstrumentSerializer
from positions.models import Position


class PositionSerializer(serializers.ModelSerializer):
    instrument = InstrumentSerializer(read_only=True)

    class Meta:
        model = Position
        fields = '__all__'


class PositionCreateSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)

    class Meta:
        model = Position
        fields = [
            'id',
            'portfolio',
            'instrument',
            'side',
            'entry_price',
            'current_price',
            'quantity',
        ]

    def validate_portfolio(self, value):
        user = self.context['request'].user
        is_admin = user.groups.filter(name='Admin').exists()

        if not is_admin and value.user != user:
            raise serializers.ValidationError(
                'You can only create positions in your own portfolios.'
            )

        return value

    def validate_entry_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Entry price must be greater than zero.'
            )
        return value

    def validate_current_price(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError(
                'Current price must be greater than zero.'
            )
        return value

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Quantity must be greater than zero.'
            )
        return value

    def create(self, validated_data):
        position = Position(**validated_data)
        self.calculate_unrealized_pnl(position)
        position.save()
        return position

    @staticmethod
    def calculate_unrealized_pnl(position):
        if position.current_price is None:
            position.unrealized_pnl = Decimal('0.00')
            return

        if position.side == Position.PositionSide.BUY:
            result = (
                position.current_price - position.entry_price
            ) * position.quantity
        else:
            result = (
                position.entry_price - position.current_price
            ) * position.quantity

        position.unrealized_pnl = round(result, 2)


class PositionUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Position
        fields = [
            'side',
            'entry_price',
            'current_price',
            'quantity',
        ]

    def validate_entry_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Entry price must be greater than zero.'
            )
        return value

    def validate_current_price(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError(
                'Current price must be greater than zero.'
            )
        return value

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Quantity must be greater than zero.'
            )
        return value

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        PositionCreateSerializer.calculate_unrealized_pnl(instance)
        instance.save()

        return instance