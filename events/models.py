"""Modèles pour la gestion des événements des associations."""

from django.db import models
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.conf import settings
from django.utils import timezone


class Event(models.Model):
    """Représente un événement organisé par une association."""

    # Statuts de l'événement
    STATUS_DRAFT = "draft"
    STATUS_PUBLISHED = "published"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_DRAFT, "Brouillon"),
        (STATUS_PUBLISHED, "Publié"),
        (STATUS_CANCELLED, "Annulé"),
    ]

    # Relations
    association = models.ForeignKey(
        "associations.Association",
        on_delete=models.CASCADE,
        related_name="events",
        verbose_name="Association",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_events",
        verbose_name="Créé par",
    )

    # Informations de base
    title = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(verbose_name="Description")

    # Dates
    start_date = models.DateTimeField(verbose_name="Date et heure de début")
    end_date = models.DateTimeField(verbose_name="Date et heure de fin")

    # Lieu
    location = models.CharField(max_length=300, verbose_name="Lieu")
    is_online = models.BooleanField(default=False, verbose_name="Événement en ligne")
    online_url = models.URLField(blank=True, verbose_name="URL de l'événement en ligne")

    # Média
    poster = models.ImageField(
        upload_to="events/posters/%Y/%m/",
        blank=True,
        verbose_name="Affiche",
        help_text="Image de l'affiche (optionnel)",
    )

    # Tarification
    is_free = models.BooleanField(default=True, verbose_name="Événement gratuit")

    # Participants
    max_participants = models.PositiveIntegerField(
        verbose_name="Nombre maximum de participants",
        help_text="0 pour illimité",
        default=0,
    )

    # Statut et gestion
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_DRAFT,
        db_index=True,
        verbose_name="Statut",
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Créé le")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Modifié le")

    class Meta:
        ordering = ["start_date"]
        verbose_name = "Événement"
        verbose_name_plural = "Événements"
        indexes = [
            models.Index(fields=["status", "start_date"]),
            models.Index(fields=["association", "status"]),
        ]

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self):
        return reverse("events:detail", kwargs={"pk": self.pk})

    def clean(self):
        """Validation des dates."""
        super().clean()
        if self.start_date and self.end_date:
            if self.end_date <= self.start_date:
                raise ValidationError(
                    "La date de fin doit être après la date de début."
                )

    @property
    def is_upcoming(self) -> bool:
        """Retourne True si l'événement est à venir."""
        return self.start_date > timezone.now()

    @property
    def is_ongoing(self) -> bool:
        """Retourne True si l'événement est en cours."""
        now = timezone.now()
        return self.start_date <= now <= self.end_date

    @property
    def is_past(self) -> bool:
        """Retourne True si l'événement est passé."""
        return self.end_date < timezone.now()

    @property
    def is_published(self) -> bool:
        """Retourne True si l'événement est publié."""
        return self.status == self.STATUS_PUBLISHED

    @property
    def display_price(self) -> str:
        """Retourne le prix à afficher."""
        if self.is_free:
            return "Gratuit"

        pricings = self.pricings.all()
        if not pricings:
            return "Prix sur demande"

        prices = [p.price for p in pricings]
        if len(prices) == 1:
            return f"{prices[0]} €"

        return f"À partir de {min(prices)} €"


class EventPricing(models.Model):
    """Représente une formule tarifaire pour un événement."""

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="pricings",
        verbose_name="Événement",
    )
    name = models.CharField(max_length=100, verbose_name="Nom de la formule")
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Prix",
    )
    description = models.TextField(blank=True, verbose_name="Description (optionnel)")

    class Meta:
        ordering = ["price"]
        verbose_name = "Formule tarifaire"
        verbose_name_plural = "Formules tarifaires"

    def __str__(self) -> str:
        return f"{self.name} - {self.price} €"
