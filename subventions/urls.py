from django.urls import path
from . import views


app_name = "subventions"


urlpatterns = [
    # Admin - Gestion des périodes
    path(
        "admin/periodes/",
        views.SubventionPeriodListView.as_view(),
        name="admin_period_list",
    ),
    path(
        "admin/periodes/creer/",
        views.SubventionPeriodCreateView.as_view(),
        name="admin_period_create",
    ),
    path(
        "admin/periodes/<int:pk>/modifier/",
        views.SubventionPeriodUpdateView.as_view(),
        name="admin_period_update",
    ),
    path(
        "admin/periodes/<int:pk>/supprimer/",
        views.SubventionPeriodDeleteView.as_view(),
        name="admin_period_delete",
    ),
    # Admin - Gestion des demandes
    path(
        "admin/periodes/<int:period_pk>/demandes/",
        views.SubventionRequestListView.as_view(),
        name="admin_request_list",
    ),
    path(
        "admin/demandes/<int:pk>/",
        views.SubventionRequestDetailView.as_view(),
        name="admin_request_detail",
    ),
    path(
        "admin/demandes/<int:pk>/valider/",
        views.SubventionRequestValidateView.as_view(),
        name="admin_request_validate",
    ),
    # Association - Demandes
    path(
        "periodes-ouvertes/",
        views.OpenPeriodsListView.as_view(),
        name="open_periods",
    ),
    path(
        "mes-demandes/",
        views.MySubventionRequestsListView.as_view(),
        name="my_requests",
    ),
    path(
        "demandes/<int:pk>/",
        views.SubventionRequestDetailUserView.as_view(),
        name="request_detail",
    ),
    path(
        "periodes/<int:period_pk>/associations/<int:association_pk>/demander/",
        views.SubventionRequestCreateView.as_view(),
        name="request_create",
    ),
]
