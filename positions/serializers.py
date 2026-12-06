from rest_framework import serializers

from instruments.serializers import InstrumentSerializer
from positions.models import Position


class PositionSerializer(serializers.ModelSerializer):
    instrument = InstrumentSerializer(read_only=True)

    class Meta:
        model = Position
        fields = '__all__'