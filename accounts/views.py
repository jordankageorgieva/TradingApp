
from django.contrib.auth import get_user_model
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema

from rest_framework.generics import CreateAPIView, ListAPIView, get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

from accounts.permissions import IsAdminGroup
from accounts.serializers import UserSerializer

from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from accounts.permissions import IsAdminGroup
from accounts.serializers import UserRoleUpdateSerializer

UserModel = get_user_model()

class UserCreationView(CreateAPIView):
    permission_classes = [AllowAny]
    queryset = UserModel.objects.all()
    serializer_class = UserSerializer

class UserListAPIView(ListAPIView):
    queryset = UserModel.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminGroup]

class UserRoleUpdateAPIView(APIView):
    permission_classes = [IsAdminGroup]

    @extend_schema(
        request=UserRoleUpdateSerializer,
        responses={
            200: UserRoleUpdateSerializer,
            400: OpenApiTypes.OBJECT,
            403: OpenApiTypes.OBJECT,
        },
        summary='Update user role',
        description='Admin can assign Admin, Trader or ReadOnly role to a user.'
    )
    def patch(self, request, pk):
        serializer = UserRoleUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_role = serializer.validated_data['role']

        with transaction.atomic():
            user = get_object_or_404(
                UserModel.objects.select_for_update(),
                pk=pk
            )

            admin_group, _ = Group.objects.get_or_create(name='Admin')

            # Lock Admin group to protect the last administrator.
            admin_group = Group.objects.select_for_update().get(
                pk=admin_group.pk
            )

            is_current_admin = user.groups.filter(
                pk=admin_group.pk
            ).exists()

            if is_current_admin and new_role != 'Admin':
                if admin_group.user_set.count() <= 1:
                    return Response(
                        {'error': 'Cannot remove the last administrator.'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            new_group, _ = Group.objects.get_or_create(name=new_role)

            role_groups = Group.objects.filter(
                name__in=['ReadOnly', 'Admin', 'Trader', ]
            )

            user.groups.remove(*role_groups)
            user.groups.add(new_group)

        return Response({
            'user_id': user.id,
            'username': user.username,
            'role': new_role
        })