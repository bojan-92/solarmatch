from django.urls import path

from .views import (
    InstallerQuoteListView,
    ProjectDetailView,
    ProjectListCreateView,
    ProjectQuotesView,
    InstallerQuoteDetailView,
    WithdrawQuoteView,
    AcceptQuoteView,
)

urlpatterns = [
    path("projects", ProjectListCreateView.as_view()),
    path("projects/<int:pk>", ProjectDetailView.as_view()),
    path("projects/<int:pk>/quotes", ProjectQuotesView.as_view()),
    path("quotes", InstallerQuoteListView.as_view()),
    path("quotes/<int:pk>", InstallerQuoteDetailView.as_view()),
    path("quotes/<int:pk>/withdraw", WithdrawQuoteView.as_view()),
    path("quotes/<int:pk>/accept", AcceptQuoteView.as_view()),
]
