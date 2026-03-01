"""Formulaires pour la gestion des événements."""

from django import forms
from django.core.exceptions import ValidationError
from django.forms import inlineformset_factory
from django.utils import timezone
from decimal import Decimal

from .models import Event, EventPricing


class EventCreateForm(forms.ModelForm):
    """Formulaire de création d'un événement."""

    class Meta:
        model = Event
        fields = [
            "title",
            "description",
            "start_date",
            "end_date",
            "location",
            "is_online",
            "online_url",
            "poster",
            "is_free",
            "max_participants",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "placeholder": "Titre de l'événement",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Décrivez votre événement...",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "start_date": forms.DateTimeInput(
                attrs={
                    "type": "datetime-local",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                },
                format="%Y-%m-%dT%H:%M",
            ),
            "end_date": forms.DateTimeInput(
                attrs={
                    "type": "datetime-local",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                },
                format="%Y-%m-%dT%H:%M",
            ),
            "location": forms.TextInput(
                attrs={
                    "placeholder": "Adresse ou lieu de l'événement",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "online_url": forms.URLInput(
                attrs={
                    "placeholder": "https://...",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "poster": forms.FileInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "max_participants": forms.NumberInput(
                attrs={
                    "placeholder": "0 pour illimité",
                    "min": "0",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
        }
        labels = {
            "title": "Titre",
            "description": "Description",
            "start_date": "Date et heure de début",
            "end_date": "Date et heure de fin",
            "location": "Lieu",
            "is_online": "Événement en ligne",
            "online_url": "URL de l'événement",
            "poster": "Affiche (optionnel)",
            "is_free": "Événement gratuit",
            "max_participants": "Nombre maximum de participants",
        }
        help_texts = {
            "poster": "Format recommandé : 1920x1080px (optionnel)",
            "max_participants": "0 pour illimité",
            "online_url": "Requis si l'événement est en ligne",
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        self.association = kwargs.pop("association", None)
        super().__init__(*args, **kwargs)

    def clean(self):
        """Validation globale du formulaire."""
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        is_online = cleaned_data.get("is_online")
        online_url = cleaned_data.get("online_url")
        is_free = cleaned_data.get("is_free")

        # Validation des dates
        if start_date and end_date:
            if end_date <= start_date:
                raise ValidationError(
                    "La date de fin doit être après la date de début."
                )

            # Vérifier que l'événement n'est pas dans le passé
            if start_date < timezone.now():
                raise ValidationError(
                    "La date de début ne peut pas être dans le passé."
                )

        # Validation URL si en ligne
        if is_online and not online_url:
            self.add_error(
                "online_url",
                "L'URL est requise pour un événement en ligne.",
            )

        return cleaned_data

    def save(self, commit=True):
        """Sauvegarde l'événement avec l'association et le créateur."""
        event = super().save(commit=False)
        event.association = self.association
        event.created_by = self.user
        event.status = Event.STATUS_DRAFT

        if commit:
            event.save()

        return event


class EventUpdateForm(forms.ModelForm):
    """Formulaire de modification d'un événement."""

    class Meta:
        model = Event
        fields = [
            "title",
            "description",
            "start_date",
            "end_date",
            "location",
            "is_online",
            "online_url",
            "poster",
            "is_free",
            "max_participants",
            "status",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 5,
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "start_date": forms.DateTimeInput(
                attrs={
                    "type": "datetime-local",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                },
                format="%Y-%m-%dT%H:%M",
            ),
            "end_date": forms.DateTimeInput(
                attrs={
                    "type": "datetime-local",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                },
                format="%Y-%m-%dT%H:%M",
            ),
            "location": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "online_url": forms.URLInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "poster": forms.FileInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "max_participants": forms.NumberInput(
                attrs={
                    "min": "0",
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
            "status": forms.Select(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
        }
        labels = {
            "title": "Titre",
            "description": "Description",
            "start_date": "Date et heure de début",
            "end_date": "Date et heure de fin",
            "location": "Lieu",
            "is_online": "Événement en ligne",
            "online_url": "URL de l'événement",
            "poster": "Affiche",
            "is_free": "Événement gratuit",
            "max_participants": "Nombre maximum de participants",
            "status": "Statut",
        }
        help_texts = {
            "status": "Brouillon : visible uniquement par vous | Publié : visible publiquement",
        }

    def clean(self):
        """Validation globale du formulaire."""
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        is_online = cleaned_data.get("is_online")
        online_url = cleaned_data.get("online_url")

        # Validation des dates
        if start_date and end_date:
            if end_date <= start_date:
                raise ValidationError(
                    "La date de fin doit être après la date de début."
                )

        # Validation URL si en ligne
        if is_online and not online_url:
            self.add_error(
                "online_url",
                "L'URL est requise pour un événement en ligne.",
            )

        return cleaned_data


class EventPricingForm(forms.ModelForm):
    """Formulaire pour une formule tarifaire."""

    class Meta:
        model = EventPricing
        fields = ["name", "price", "description"]
        widgets = {
            "name": forms.TextInput(
                attrs={
                    "placeholder": "Ex: Tarif adulte, Tarif réduit...",
                    "class": "w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all text-sm",
                }
            ),
            "price": forms.NumberInput(
                attrs={
                    "placeholder": "15.00",
                    "step": "0.01",
                    "min": "0",
                    "class": "w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all text-sm",
                }
            ),
            "description": forms.TextInput(
                attrs={
                    "placeholder": "Ex: Moins de 12 ans, Étudiants... (optionnel)",
                    "class": "w-full px-3 py-2 rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all text-sm",
                }
            ),
        }
        labels = {
            "name": "Nom de la formule",
            "price": "Prix (€)",
            "description": "Description (optionnel)",
        }

    def clean_price(self):
        """Validation du prix."""
        price = self.cleaned_data.get("price")
        if price is not None and price < 0:
            raise ValidationError("Le prix ne peut pas être négatif.")
        return price


# Formset pour gérer plusieurs tarifs
EventPricingFormSet = inlineformset_factory(
    Event,
    EventPricing,
    form=EventPricingForm,
    extra=1,
    can_delete=True,
    min_num=0,
    validate_min=False,
)
