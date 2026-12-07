from rest_framework import serializers

from trading.models import Trade


class TradeSerializer(serializers.ModelSerializer):

    class Meta:
        model = Trade
        fields = '__all__'

class TradeCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Trade
        fields = [
            'portfolio',
            'instrument',
            'side',
            'entry_price',
            'stop_loss',
            'take_profit',
            'quantity',
        ]

    def validate_portfolio(self, value):
        user = self.context['request'].user

        if value.user != user:
            raise serializers.ValidationError(
                'You can only create trades in your own portfolios.'
            )

        return value

class TradeCloseSerializer(serializers.ModelSerializer):

    class Meta:
        model = Trade
        fields = ['exit_price']