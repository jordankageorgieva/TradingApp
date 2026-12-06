from rest_framework import serializers

from instruments.models import Instrument


class InstrumentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Instrument
        fields = [
            'id',
            'symbol',
            'name',
            'instrument_type',
            'required_margin',
            'price_precision',
            'is_active',
        ]