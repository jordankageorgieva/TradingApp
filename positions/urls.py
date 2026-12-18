from django.urls import path

from positions.views import (
    PositionListAPIView,
    PositionDetailAPIView,
)

urlpatterns = [
    path('', PositionListAPIView.as_view(), name='position-list'),
    path('<int:pk>/', PositionDetailAPIView.as_view(), name='position-detail'),
]