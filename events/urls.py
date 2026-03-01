"""URLs pour l'app events."""

from django.urls import path
from . import views


app_name = "events"


urlpatterns = [
    # Vues publiques
    path("", views.EventListView.as_view(), name="list"),
    path("<int:pk>/", views.EventDetailView.as_view(), name="detail"),
    # Gestion par l'utilisateur
    path("mes-evenements/", views.MyEventsListView.as_view(), name="my_list"),
    path(
        "creer/<int:association_pk>/",
        views.EventCreateView.as_view(),
        name="create",
    ),
    path("<int:pk>/modifier/", views.EventUpdateView.as_view(), name="update"),
]
