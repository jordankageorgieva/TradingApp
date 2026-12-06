from django.contrib.auth import get_user_model
from django.shortcuts import render
from rest_framework.generics import CreateAPIView, ListAPIView
from rest_framework.permissions import AllowAny

from accounts.serializers import UserSerializer

UserModel = get_user_model()

# Create your views here.
class UserCreationView(CreateAPIView):
    permission_classes = [AllowAny]
    queryset = UserModel.objects.all()
    serializer_class = UserSerializer


class UserListAPIView(ListAPIView):
    queryset = UserModel.objects.all()
    serializer_class = UserSerializer
