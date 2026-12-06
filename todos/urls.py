from django.urls import path
from rest_framework.views import APIView

from todos.views import TodoListCreateAPIView, TodoDetailAPIView, CategoryListAPIView

urlpatterns = [
    path('', TodoListCreateAPIView.as_view(), name='todo-list'),
    path('<int:pk>/', TodoDetailAPIView.as_view(), name='todo-detail'),
    path('categories/', CategoryListAPIView.as_view(), name='category-list'),  # Placeholder for category list view
]