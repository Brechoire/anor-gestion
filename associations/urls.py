from django.urls import path
from . import views


app_name = "associations"


urlpatterns = [
    # Vues publiques
    path("", views.AssociationListView.as_view(), name="list"),
    path("<int:pk>/", views.AssociationDetailView.as_view(), name="detail"),
    # Gestion par l'utilisateur connecté
    path("mes-associations/", views.MyAssociationsListView.as_view(), name="my_list"),
    path("creer/", views.AssociationCreateView.as_view(), name="create"),
    path("<int:pk>/modifier/", views.AssociationUpdateView.as_view(), name="update"),
    # Modification des membres du bureau
    path(
        "<int:pk>/membres/modifier/",
        views.AssociationOfficeUpdateView.as_view(),
        name="office_update",
    ),
    # Admin - Validation
    path(
        "admin/validation/",
        views.AssociationValidationListView.as_view(),
        name="admin_validation_list",
    ),
    path(
        "admin/validation/<int:pk>/",
        views.AssociationValidateView.as_view(),
        name="admin_validate",
    ),
]
