"""Vues pour la gestion des événements des associations."""

from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.urls import reverse_lazy, reverse
from django.shortcuts import get_object_or_404, redirect
from django.db.models import Q
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

from associations.models import Association
from .models import Event
from .forms import EventCreateForm, EventUpdateForm, EventPricingFormSet


# ==================== VUES PUBLIQUES ====================


class EventListView(ListView):
    """Liste publique des événements publiés à venir."""

    model = Event
    template_name = "events/event_list.html"
    context_object_name = "events"
    paginate_by = 12

    def get_queryset(self):
        return (
            Event.objects.filter(
                status=Event.STATUS_PUBLISHED,
                end_date__gte=timezone.now(),  # Événements à venir ou en cours
            )
            .select_related("association")
            .order_by("start_date")
        )


class EventDetailView(DetailView):
    """Détail public d'un événement publié."""

    model = Event
    template_name = "events/event_detail.html"
    context_object_name = "event"

    def get_queryset(self):
        # Afficher uniquement les événements publiés au public
        # Mais le créateur peut voir ses propres brouillons
        if self.request.user.is_authenticated:
            return Event.objects.filter(
                Q(status=Event.STATUS_PUBLISHED)
                | Q(
                    status=Event.STATUS_DRAFT,
                    created_by=self.request.user,
                )
            ).select_related("association")
        return Event.objects.filter(status=Event.STATUS_PUBLISHED).select_related(
            "association"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        event = self.get_object()

        # Tarifs de l'événement
        context["pricings"] = event.pricings.all()

        # Vérifier si l'utilisateur est le propriétaire
        if self.request.user.is_authenticated:
            context["is_owner"] = (
                event.association.validated_by == self.request.user
                or self.request.user.is_superuser
            )
        else:
            context["is_owner"] = False

        return context


# ==================== VUES DE GESTION PAR L'UTILISATEUR ====================


class MyEventsListView(LoginRequiredMixin, ListView):
    """Liste des événements des associations de l'utilisateur."""

    template_name = "events/my_events.html"
    context_object_name = "events"
    paginate_by = 20

    def get_queryset(self):
        # Récupérer les associations de l'utilisateur
        user_associations = Association.objects.filter(validated_by=self.request.user)

        return (
            Event.objects.filter(association__in=user_associations)
            .select_related("association")
            .order_by("-created_at")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Compter les événements par statut
        user_associations = Association.objects.filter(validated_by=self.request.user)
        events = Event.objects.filter(association__in=user_associations)

        context["published_count"] = events.filter(
            status=Event.STATUS_PUBLISHED
        ).count()
        context["draft_count"] = events.filter(status=Event.STATUS_DRAFT).count()
        context["cancelled_count"] = events.filter(
            status=Event.STATUS_CANCELLED
        ).count()

        return context


class EventCreateView(LoginRequiredMixin, CreateView):
    """Création d'un événement par le propriétaire d'une association."""

    model = Event
    form_class = EventCreateForm
    template_name = "events/event_form.html"

    def dispatch(self, request, *args, **kwargs):
        # Vérifier que l'utilisateur a une association
        association_pk = kwargs.get("association_pk")
        try:
            self.association = Association.objects.get(
                pk=association_pk,
                validated_by=request.user,
            )
        except Association.DoesNotExist:
            messages.error(
                request,
                f"L'association demandée (ID: {association_pk}) n'existe pas ou vous n'avez pas la permission d'y accéder.",
            )
            return redirect("events:list")
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        kwargs["association"] = self.association
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)

        # Sauvegarder les tarifs
        pricing_formset = EventPricingFormSet(self.request.POST, instance=self.object)
        if pricing_formset.is_valid():
            pricing_formset.save()

        messages.success(
            self.request,
            f"L'événement '{self.object.title}' a été créé en brouillon. "
            "N'oubliez pas de le publier !",
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Créer un événement"
        context["submit_label"] = "Créer l'événement"
        context["association"] = self.association

        if self.request.POST:
            context["pricing_formset"] = EventPricingFormSet(self.request.POST)
        else:
            context["pricing_formset"] = EventPricingFormSet()

        return context

    def get_success_url(self):
        return reverse("events:my_list")


class EventUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Modification d'un événement par son propriétaire."""

    model = Event
    form_class = EventUpdateForm
    template_name = "events/event_form.html"

    def test_func(self):
        event = self.get_object()
        return (
            event.association.validated_by == self.request.user
            or self.request.user.is_superuser
        )

    def handle_no_permission(self):
        messages.error(
            self.request,
            "Vous n'avez pas la permission de modifier cet événement.",
        )
        return redirect("events:list")

    def form_valid(self, form):
        response = super().form_valid(form)

        # Sauvegarder les tarifs
        pricing_formset = EventPricingFormSet(self.request.POST, instance=self.object)
        if pricing_formset.is_valid():
            pricing_formset.save()

        messages.success(
            self.request, f"L'événement '{self.object.title}' a été mis à jour."
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Modifier l'événement"
        context["submit_label"] = "Enregistrer les modifications"
        context["association"] = self.object.association

        if self.request.POST:
            context["pricing_formset"] = EventPricingFormSet(
                self.request.POST, instance=self.object
            )
        else:
            context["pricing_formset"] = EventPricingFormSet(instance=self.object)

        return context

    def get_success_url(self):
        return reverse("events:detail", kwargs={"pk": self.object.pk})
