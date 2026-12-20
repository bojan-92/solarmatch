from django.urls import path

from .views import (
    AcceptQuoteView,
    InstallerQuoteDetailView,
    InstallerQuoteListView,
    ProjectDetailView,
    ProjectListCreateView,
    ProjectQuotesView,
    WithdrawQuoteView,
    ChoicesView,
)

urlpatterns = [
    path("projects", ProjectListCreateView.as_view()),
    path("projects/<int:pk>", ProjectDetailView.as_view()),
    path("projects/<int:pk>/quotes", ProjectQuotesView.as_view()),
    path("quotes", InstallerQuoteListView.as_view()),
    path("quotes/<int:pk>", InstallerQuoteDetailView.as_view()),
    path("quotes/<int:pk>/withdraw", WithdrawQuoteView.as_view()),
    path("quotes/<int:pk>/accept", AcceptQuoteView.as_view()),
    path("choices", ChoicesView.as_view()),
]
