from django.urls import path

from .views import TournamentOptionsView, TournamentRegistrationView

urlpatterns = [
    path('options/', TournamentOptionsView.as_view(), name='tournament-options'),
    path('register/', TournamentRegistrationView.as_view(), name='tournament-register'),
]
