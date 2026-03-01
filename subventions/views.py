from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
    FormView,
)
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.shortcuts import get_object_or_404, redirect
from django.db.models import Sum
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone

from .models import SubventionPeriod, SubventionRequest, SubventionDocument
from .forms import SubventionPeriodForm, SubventionRequestForm, SubventionValidationForm
from associations.models import Association


# ==================== VUES ADMIN ====================


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin pour vérifier que l'utilisateur est admin."""

    def test_func(self):
        return self.request.user.is_superuser

    def handle_no_permission(self):
        messages.error(self.request, "Accès réservé aux administrateurs.")
        return redirect("home:index")


class SubventionPeriodListView(AdminRequiredMixin, ListView):
    """Liste des périodes de subvention (admin)."""

    model = SubventionPeriod
    template_name = "subventions/admin/period_list.html"
    context_object_name = "periods"
    paginate_by = 20


class SubventionPeriodCreateView(AdminRequiredMixin, CreateView):
    """Création d'une période de subvention (admin)."""

    model = SubventionPeriod
    form_class = SubventionPeriodForm
    template_name = "subventions/admin/period_form.html"
    success_url = reverse_lazy("subventions:admin_period_list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)

        # Envoyer une notification si la période est ouverte
        if form.instance.status == SubventionPeriod.STATUS_OPEN:
            self._notify_associations(form.instance)

        messages.success(
            self.request, f"La période '{form.instance.title}' a été créée avec succès."
        )
        return response

    def _notify_associations(self, period):
        """Envoie une notification aux associations quand une période s'ouvre."""
        from associations.models import Association

        associations = Association.objects.filter(status=Association.STATUS_ACTIVE)

        for association in associations:
            if association.email:
                subject = f"Nouvelle période de demande de subvention - {period.year}"
                message = render_to_string(
                    "subventions/emails/period_opened.txt",
                    {
                        "association": association,
                        "period": period,
                        "site_name": getattr(settings, "SITE_NAME", "Mon Site"),
                    },
                )
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=getattr(
                        settings, "DEFAULT_FROM_EMAIL", "noreply@example.com"
                    ),
                    recipient_list=[association.email],
                    fail_silently=True,
                )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Créer une période de subvention"
        context["submit_label"] = "Créer la période"
        return context


class SubventionPeriodUpdateView(AdminRequiredMixin, UpdateView):
    """Modification d'une période de subvention (admin)."""

    model = SubventionPeriod
    form_class = SubventionPeriodForm
    template_name = "subventions/admin/period_form.html"
    success_url = reverse_lazy("subventions:admin_period_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request, f"La période '{form.instance.title}' a été mise à jour."
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Modifier la période de subvention"
        context["submit_label"] = "Enregistrer les modifications"
        return context


class SubventionPeriodDeleteView(AdminRequiredMixin, DeleteView):
    """Suppression d'une période de subvention (admin)."""

    model = SubventionPeriod
    template_name = "subventions/admin/period_confirm_delete.html"
    success_url = reverse_lazy("subventions:admin_period_list")

    def delete(self, request, *args, **kwargs):
        period = self.get_object()
        messages.success(request, f"La période '{period.title}' a été supprimée.")
        return super().delete(request, *args, **kwargs)


class SubventionRequestListView(AdminRequiredMixin, ListView):
    """Liste des demandes de subvention pour une période (admin)."""

    template_name = "subventions/admin/request_list.html"
    context_object_name = "requests"
    paginate_by = 20

    def get_queryset(self):
        self.period = get_object_or_404(
            SubventionPeriod, pk=self.kwargs.get("period_pk")
        )
        return SubventionRequest.objects.filter(period=self.period).select_related(
            "association"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["period"] = self.period

        # Calcul des totaux
        requests = self.get_queryset()
        context["total_requested"] = (
            requests.aggregate(total=Sum("requested_amount"))["total"] or 0
        )
        context["total_validated"] = (
            requests.filter(status=SubventionRequest.STATUS_VALIDATED).aggregate(
                total=Sum("requested_amount")
            )["total"]
            or 0
        )
        context["count_pending"] = requests.filter(
            status=SubventionRequest.STATUS_PENDING
        ).count()
        context["count_validated"] = requests.filter(
            status=SubventionRequest.STATUS_VALIDATED
        ).count()
        context["count_rejected"] = requests.filter(
            status=SubventionRequest.STATUS_REJECTED
        ).count()

        return context


class SubventionRequestDetailView(AdminRequiredMixin, DetailView):
    """Détail d'une demande de subvention (admin)."""

    model = SubventionRequest
    template_name = "subventions/admin/request_detail.html"
    context_object_name = "request_obj"


class SubventionRequestValidateView(AdminRequiredMixin, FormView):
    """Validation ou refus d'une demande (admin)."""

    template_name = "subventions/admin/request_validate.html"
    form_class = SubventionValidationForm

    def dispatch(self, request, *args, **kwargs):
        self.subvention_request = get_object_or_404(
            SubventionRequest, pk=self.kwargs.get("pk")
        )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        action = form.cleaned_data["action"]

        if action == SubventionValidationForm.ACTION_VALIDATE:
            self.subvention_request.validate(self.request.user)
            self._send_validation_email()
            messages.success(
                self.request,
                f"La demande de {self.subvention_request.association.name} a été validée.",
            )
        else:
            reason = form.cleaned_data["rejection_reason"]
            self.subvention_request.reject(self.request.user, reason)
            self._send_rejection_email(reason)
            messages.info(
                self.request,
                f"La demande de {self.subvention_request.association.name} a été refusée.",
            )

        return redirect(
            "subventions:admin_request_list",
            period_pk=self.subvention_request.period.pk,
        )

    def _send_validation_email(self):
        """Envoie un email de confirmation de validation."""
        association = self.subvention_request.association
        if association.email:
            subject = f"Votre demande de subvention {self.subvention_request.period.year} a été validée"
            message = render_to_string(
                "subventions/emails/request_validated.txt",
                {
                    "association": association,
                    "request": self.subvention_request,
                    "site_name": getattr(settings, "SITE_NAME", "Mon Site"),
                },
            )
            send_mail(
                subject=subject,
                message=message,
                from_email=getattr(
                    settings, "DEFAULT_FROM_EMAIL", "noreply@example.com"
                ),
                recipient_list=[association.email],
                fail_silently=True,
            )

    def _send_rejection_email(self, reason):
        """Envoie un email de notification de refus."""
        association = self.subvention_request.association
        if association.email:
            subject = (
                f"Votre demande de subvention {self.subvention_request.period.year}"
            )
            message = render_to_string(
                "subventions/emails/request_rejected.txt",
                {
                    "association": association,
                    "request": self.subvention_request,
                    "reason": reason,
                    "site_name": getattr(settings, "SITE_NAME", "Mon Site"),
                },
            )
            send_mail(
                subject=subject,
                message=message,
                from_email=getattr(
                    settings, "DEFAULT_FROM_EMAIL", "noreply@example.com"
                ),
                recipient_list=[association.email],
                fail_silently=True,
            )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["request_obj"] = self.subvention_request
        return context


# ==================== VUES ASSOCIATION ====================


class AssociationSubventionMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin pour vérifier que l'utilisateur est propriétaire de l'association."""

    def test_func(self):
        association = self.get_association()
        return (
            association.validated_by == self.request.user
            or self.request.user.is_superuser
        )

    def handle_no_permission(self):
        messages.error(
            self.request, "Vous n'avez pas la permission d'accéder à cette demande."
        )
        return redirect("associations:my_list")

    def get_association(self):
        return get_object_or_404(Association, pk=self.kwargs.get("association_pk"))


class OpenPeriodsListView(LoginRequiredMixin, ListView):
    """Liste des périodes ouvertes pour les associations."""

    template_name = "subventions/association/periods_list.html"
    context_object_name = "periods"

    def get_queryset(self):
        now = timezone.now()
        return SubventionPeriod.objects.filter(
            status=SubventionPeriod.STATUS_OPEN,
            start_date__lte=now,
            end_date__gte=now,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Pour chaque période, vérifier si l'asso a déjà fait une demande
        from associations.models import Association

        user_associations = Association.objects.filter(validated_by=self.request.user)

        periods_data = []
        for period in self.get_queryset():
            existing_requests = SubventionRequest.objects.filter(
                period=period, association__in=user_associations
            ).select_related("association")

            periods_data.append(
                {
                    "period": period,
                    "existing_requests": existing_requests,
                }
            )

        context["periods_data"] = periods_data
        return context


class SubventionRequestCreateView(LoginRequiredMixin, CreateView):
    """Création d'une demande de subvention par une association."""

    model = SubventionRequest
    form_class = SubventionRequestForm
    template_name = "subventions/association/request_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.period = get_object_or_404(
            SubventionPeriod,
            pk=self.kwargs.get("period_pk"),
            status=SubventionPeriod.STATUS_OPEN,
        )
        self.association = get_object_or_404(
            Association, pk=self.kwargs.get("association_pk")
        )

        # Vérifier que l'utilisateur est propriétaire
        if (
            self.association.validated_by != request.user
            and not request.user.is_superuser
        ):
            messages.error(
                request,
                "Vous n'avez pas la permission de faire une demande pour cette association.",
            )
            return redirect("associations:my_list")

        # Vérifier qu'une demande n'existe pas déjà
        if SubventionRequest.objects.filter(
            period=self.period, association=self.association
        ).exists():
            messages.error(
                request, "Vous avez déjà fait une demande pour cette période."
            )
            return redirect("subventions:my_requests")

        # Vérifier que le bureau est complet (président + trésorier obligatoires)
        office_members = self.association.get_office_members()
        has_president = any(
            "Président" in member.get("role", "") for member in office_members
        )
        has_treasurer = any(
            "Trésorier" in member.get("role", "") for member in office_members
        )

        if not has_president or not has_treasurer:
            messages.error(
                request,
                "Vous devez avoir un Président et un Trésorier dans votre bureau pour soumettre une demande de subvention.",
            )
            return redirect("associations:office_update", pk=self.association.pk)

        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["period"] = self.period
        return kwargs

    def form_valid(self, form):
        form.instance.period = self.period
        form.instance.association = self.association

        response = super().form_valid(form)

        # Sauvegarder les documents
        self._save_documents(form)

        messages.success(
            self.request, "Votre demande de subvention a été soumise avec succès."
        )
        return response

    def _save_documents(self, form):
        """Sauvegarde les documents joints."""
        document_mapping = {
            "doc_comptes": SubventionDocument.DOC_TYPE_COMPTES,
            "doc_assurance": SubventionDocument.DOC_TYPE_ASSURANCE,
            "doc_statuts": SubventionDocument.DOC_TYPE_STATUTS,
            "doc_rib": SubventionDocument.DOC_TYPE_RIB,
            "doc_pv_ag": SubventionDocument.DOC_TYPE_PV_AG,
        }

        for field_name, doc_type in document_mapping.items():
            file = form.cleaned_data.get(field_name)
            if file:
                SubventionDocument.objects.create(
                    request=self.object,
                    document_type=doc_type,
                    file=file,
                    original_name=file.name,
                )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["period"] = self.period
        context["association"] = self.association
        context["title"] = f"Demande de subvention {self.period.year}"
        return context

    def get_success_url(self):
        return reverse("subventions:request_detail", kwargs={"pk": self.object.pk})


class MySubventionRequestsListView(LoginRequiredMixin, ListView):
    """Liste des demandes de l'utilisateur."""

    template_name = "subventions/association/my_requests.html"
    context_object_name = "requests"

    def get_queryset(self):
        return (
            SubventionRequest.objects.filter(
                association__validated_by=self.request.user
            )
            .select_related("period", "association")
            .order_by("-created_at")
        )


class SubventionRequestDetailUserView(LoginRequiredMixin, DetailView):
    """Détail d'une demande pour l'association."""

    model = SubventionRequest
    template_name = "subventions/association/request_detail.html"
    context_object_name = "request_obj"

    def get_queryset(self):
        return SubventionRequest.objects.filter(
            association__validated_by=self.request.user
        )
