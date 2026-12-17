from django.shortcuts import render
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny


@extend_schema(
    responses=OpenApiTypes.OBJECT
)
class HealthCheckView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            'status': 'ok',
            'message': 'TradingApp is running'
        })

# it is not a good idea to have a view that raises an exception, but it is useful for testing error handling in the frontend
class TestErrorView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        raise Exception("Test server error")