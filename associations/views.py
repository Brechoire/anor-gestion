from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    FormView,
)
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.shortcuts import get_object_or_404, redirect
from django.db.models import Q
import logging

logger = logging.getLogger(__name__)

from .models import Association, Category
from .forms import (
    AssociationCreateForm,
    AssociationUpdateForm,
    AssociationOfficeForm,
    AssociationValidationForm,
)


# ==================== VUES PUBLIQUES ====================


class AssociationListView(ListView):
    """Liste publique des associations actives."""

    model = Association
    template_name = "associations/association_list.html"
    context_object_name = "associations"
    paginate_by = 20

    def get_queryset(self):
        queryset = Association.objects.filter(
            status=Association.STATUS_ACTIVE
        ).select_related("category")

        # Filtre par catégorie
        category = self.request.GET.get("category")
        if category:
            queryset = queryset.filter(category_id=category)

        # Filtre par recherche textuelle
        search_query = self.request.GET.get("q")
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(description__icontains=search_query)
                | Q(address__icontains=search_query)
                | Q(siret__icontains=search_query)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all()
        context["current_category"] = self.request.GET.get("category")
        return context


class AssociationDetailView(DetailView):
    """Détail public d'une association."""

    model = Association
    template_name = "associations/association_detail.html"
    context_object_name = "association"

    def get_queryset(self):
        return Association.objects.filter(
            status=Association.STATUS_ACTIVE
        ).select_related("category")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        association = self.get_object()

        # Membres du bureau visibles publiquement
        office_members = association.get_office_members()
        context["office_members"] = office_members

        # Vérifier que le bureau est complet (président + trésorier)
        has_president = any(
            "Président" in member.get("role", "") for member in office_members
        )
        has_treasurer = any(
            "Trésorier" in member.get("role", "") for member in office_members
        )
        context["office_complete"] = has_president and has_treasurer
        context["missing_roles"] = []
        if not has_president:
            context["missing_roles"].append("Président")
        if not has_treasurer:
            context["missing_roles"].append("Trésorier")

        # Récupérer les demandes de subvention de cette association
        from subventions.models import SubventionPeriod, SubventionRequest
        from django.utils import timezone

        # Périodes de subvention ouvertes
        now = timezone.now()
        open_periods = SubventionPeriod.objects.filter(
            status=SubventionPeriod.STATUS_OPEN,
            start_date__lte=now,
            end_date__gte=now,
        )

        # Demandes existantes pour cette association
        existing_requests = SubventionRequest.objects.filter(
            association=association
        ).select_related("period")

        # Créer un dictionnaire des demandes par période
        requests_by_period = {}
        for req in existing_requests:
            requests_by_period[req.period_id] = req

        # Créer une liste structurée pour le template
        periods_with_requests = []
        for period in open_periods:
            request_obj = requests_by_period.get(period.id)
            periods_with_requests.append(
                {
                    "period": period,
                    "request": request_obj,
                    "has_request": request_obj is not None,
                    "status": request_obj.status if request_obj else None,
                }
            )

        context["periods_with_requests"] = periods_with_requests
        context["has_pending_request"] = existing_requests.filter(
            status=SubventionRequest.STATUS_PENDING
        ).exists()

        return context


# ==================== VUES DE GESTION PAR L'UTILISATEUR ====================


class AssociationCreateView(LoginRequiredMixin, CreateView):
    """Création d'une association par un utilisateur connecté."""

    model = Association
    form_class = AssociationCreateForm
    template_name = "associations/association_form.html"

    def form_valid(self, form):
        """Crée l'association."""
        association = form.save()

        messages.success(
            self.request,
            "Votre association a été créée avec succès. "
            "Elle sera visible après validation par un administrateur.",
        )

        return redirect("associations:my_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Créer une association"
        context["submit_label"] = "Créer l'association"
        return context


class MyAssociationsListView(LoginRequiredMixin, ListView):
    """Liste des associations de l'utilisateur connecté."""

    template_name = "associations/my_associations.html"
    context_object_name = "associations"

    def get_queryset(self):
        # Pour l'instant, on affiche toutes les associations où l'utilisateur est mentionné comme créateur
        # À améliorer plus tard avec un système de gestion des droits plus robuste
        return Association.objects.filter(
            validated_by=self.request.user
        ).select_related("category")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["pending_associations"] = Association.objects.filter(
            status=Association.STATUS_PENDING
        )
        return context


class AssociationUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Modification d'une association par son propriétaire."""

    model = Association
    form_class = AssociationUpdateForm
    template_name = "associations/association_form.html"

    def test_func(self):
        association = self.get_object()
        return (
            association.validated_by == self.request.user
            or self.request.user.is_superuser
        )

    def handle_no_permission(self):
        messages.error(
            self.request, "Vous n'avez pas la permission de modifier cette association."
        )
        return redirect("associations:list")

    def get_success_url(self):
        messages.success(self.request, "L'association a été mise à jour.")
        return reverse("associations:detail", kwargs={"pk": self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Modifier l'association"
        context["submit_label"] = "Enregistrer les modifications"
        return context


class AssociationOfficeUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Modification des membres du bureau d'une association (réservée au propriétaire)."""

    model = Association
    form_class = AssociationOfficeForm
    template_name = "associations/association_office_form.html"

    def test_func(self):
        association = self.get_object()
        return (
            association.validated_by == self.request.user
            or self.request.user.is_superuser
        )

    def handle_no_permission(self):
        messages.error(
            self.request,
            "Vous n'avez pas la permission de modifier les membres de cette association.",
        )
        return redirect("associations:list")

    def get_success_url(self):
        messages.success(self.request, "Les membres du bureau ont été mis à jour.")
        return reverse("associations:detail", kwargs={"pk": self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Gérer les membres du bureau"
        context["submit_label"] = "Enregistrer les modifications"
        return context


# ==================== VUES ADMIN ====================


class AssociationValidationListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """Liste des associations en attente de validation (admin)."""

    template_name = "associations/admin_validation_list.html"
    context_object_name = "associations"

    def test_func(self):
        return self.request.user.is_superuser

    def get_queryset(self):
        return Association.objects.filter(
            status=Association.STATUS_PENDING
        ).select_related("category")


class AssociationValidateView(LoginRequiredMixin, UserPassesTestMixin, FormView):
    """Validation ou refus d'une association par l'admin."""

    template_name = "associations/admin_validate.html"
    form_class = AssociationValidationForm

    def test_func(self):
        return self.request.user.is_superuser

    def dispatch(self, request, *args, **kwargs):
        self.association = get_object_or_404(
            Association, pk=self.kwargs.get("pk"), status=Association.STATUS_PENDING
        )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        action = form.cleaned_data["action"]

        if action == AssociationValidationForm.ACTION_VALIDATE:
            self.association.validate(self.request.user)

            messages.success(
                self.request, f"L'association '{self.association.name}' a été validée."
            )
        else:
            self.association.status = Association.STATUS_ARCHIVED
            self.association.save()

            messages.info(
                self.request, f"L'association '{self.association.name}' a été refusée."
            )

        return redirect("associations:admin_validation_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["association"] = self.association
        context["president"] = self.association.get_president()
        return context
