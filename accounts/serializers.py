from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework import serializers

UserModel = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = UserModel
        fields = ['id', 'username', 'email', 'password']

    def create(self, validated_data):
        user = UserModel.objects.create_user(**validated_data)

        trader_group, _ = Group.objects.get_or_create(name='Trader')
        user.groups.add(trader_group)

        return user


class UserRoleUpdateSerializer(serializers.Serializer):
    role = serializers.ChoiceField(
        choices=['ReadOnly', 'Admin', 'Trader',]
    )
