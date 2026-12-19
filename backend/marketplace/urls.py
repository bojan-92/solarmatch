from django.urls import path

from .views import ProjectDetailView, ProjectListCreateView

urlpatterns = [
    path("projects", ProjectListCreateView.as_view()),
    path("projects/<int:pk>", ProjectDetailView.as_view()),
]