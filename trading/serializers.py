from rest_framework import serializers

from trading.models import Trade


class TradeSerializer(serializers.ModelSerializer):

    class Meta:
        model = Trade
        fields = '__all__'

class TradeCreateSerializer(serializers.ModelSerializer):

    planned_risk = serializers.DecimalField(
        max_digits=14,
        decimal_places=2,
        required=True
    )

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
            'planned_risk',
        ]

    # def validate_portfolio(self, value):
    #     user = self.context['request'].user
    #
    #     if value.user != user:
    #         raise serializers.ValidationError(
    #             'You can only create trades in your own portfolios.'
    #         )
    #
    #     return value

    # the admin user can create trades in any portfolio, so we need to check if the user is an admin or not
    def validate_portfolio(self, value):
        user = self.context['request'].user

        is_admin = user.groups.filter(name='Admin').exists()

        if not is_admin and value.user != user:
            raise serializers.ValidationError(
                'You can only create trades in your own portfolios.'
            )

        return value

    def validate_entry_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Entry price must be greater than zero.'
            )
        return value

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Quantity must be greater than zero.'
            )
        return value

    def validate_planned_risk(self, value):
        if value is None or value <= 0:
            raise serializers.ValidationError(
                'Planned risk must be greater than zero.'
            )
        return value

    def validate(self, attrs):
        side = attrs['side']
        entry_price = attrs['entry_price']
        stop_loss = attrs.get('stop_loss')
        take_profit = attrs.get('take_profit')

        if side == Trade.TradeSide.BUY:
            if stop_loss is not None and stop_loss >= entry_price:
                raise serializers.ValidationError({
                    'stop_loss': 'For BUY, stop loss must be below entry price.'
                })

            if take_profit is not None and take_profit <= entry_price:
                raise serializers.ValidationError({
                    'take_profit': 'For BUY, take profit must be above entry price.'
                })

        elif side == Trade.TradeSide.SELL:
            if stop_loss is not None and stop_loss <= entry_price:
                raise serializers.ValidationError({
                    'stop_loss': 'For SELL, stop loss must be above entry price.'
                })

            if take_profit is not None and take_profit >= entry_price:
                raise serializers.ValidationError({
                    'take_profit': 'For SELL, take profit must be below entry price.'
                })

        return attrs

class TradeCloseSerializer(serializers.ModelSerializer):

    # exit_price = serializers.DecimalField(
    #     max_digits=14,
    #     decimal_places=5,
    #     required=True
    # )

    class Meta:
        model = Trade
        fields = ['exit_price']

    def validate_exit_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Exit price must be greater than zero.'
            )
        return value

    def update(self, instance, validated_data):
        instance.close(validated_data['exit_price'])
        return instance


class TradeUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Trade
        fields = [
            'entry_price',
            'stop_loss',
            'take_profit',
            'quantity',
            'planned_risk',
        ]

    def validate_entry_price(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Entry price must be greater than zero.'
            )
        return value

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Quantity must be greater than zero.'
            )
        return value

    def validate_planned_risk(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError(
                'Planned risk must be greater than zero.'
            )
        return value

    def validate(self, attrs):
        instance = self.instance

        side = instance.side
        entry_price = attrs.get('entry_price', instance.entry_price)
        stop_loss = attrs.get('stop_loss', instance.stop_loss)
        take_profit = attrs.get('take_profit', instance.take_profit)

        if side == Trade.TradeSide.BUY:
            if stop_loss is not None and stop_loss >= entry_price:
                raise serializers.ValidationError({
                    'stop_loss': 'For BUY, stop loss must be below entry price.'
                })

            if take_profit is not None and take_profit <= entry_price:
                raise serializers.ValidationError({
                    'take_profit': 'For BUY, take profit must be above entry price.'
                })

        elif side == Trade.TradeSide.SELL:
            if stop_loss is not None and stop_loss <= entry_price:
                raise serializers.ValidationError({
                    'stop_loss': 'For SELL, stop loss must be above entry price.'
                })

            if take_profit is not None and take_profit >= entry_price:
                raise serializers.ValidationError({
                    'take_profit': 'For SELL, take profit must be below entry price.'
                })

        return attrs
