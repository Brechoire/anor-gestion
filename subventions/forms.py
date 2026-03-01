from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal

from .models import SubventionPeriod, SubventionRequest, SubventionDocument


class SubventionPeriodForm(forms.ModelForm):
    """Formulaire de création/modification d'une période de subvention."""

    class Meta:
        model = SubventionPeriod
        fields = [
            "year",
            "title",
            "description",
            "start_date",
            "end_date",
            "max_amount",
            "status",
        ]
        widgets = {
            "year": forms.NumberInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "min": "2024",
                    "max": "2100",
                }
            ),
            "title": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "placeholder": "ex: Campagne de subvention 2026",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "rows": 4,
                    "placeholder": "Description de la période...",
                }
            ),
            "start_date": forms.DateTimeInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "type": "datetime-local",
                }
            ),
            "end_date": forms.DateTimeInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "type": "datetime-local",
                }
            ),
            "max_amount": forms.NumberInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "step": "0.01",
                    "min": "0",
                }
            ),
            "status": forms.Select(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                }
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if start_date and end_date:
            if end_date <= start_date:
                raise ValidationError(
                    "La date de fin doit être postérieure à la date de début."
                )

        return cleaned_data


class SubventionRequestForm(forms.ModelForm):
    """Formulaire de demande de subvention pour les associations."""

    # Champs pour les documents (seront gérés séparément)
    doc_comptes = forms.FileField(
        required=True,
        label="Cahier de comptes *",
        help_text="Photocopie du cahier de comptes (obligatoire, format PDF uniquement)",
        widget=forms.FileInput(
            attrs={
                "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                "accept": ".pdf",
            }
        ),
    )
    doc_assurance = forms.FileField(
        required=True,
        label="Attestation d'assurance *",
        help_text="Attestation d'assurance (obligatoire, format PDF uniquement)",
        widget=forms.FileInput(
            attrs={
                "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                "accept": ".pdf",
            }
        ),
    )
    doc_statuts = forms.FileField(
        required=False,
        label="Statuts de l'association",
        help_text="Uniquement si modifiés (format PDF uniquement)",
        widget=forms.FileInput(
            attrs={
                "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                "accept": ".pdf",
            }
        ),
    )
    doc_rib = forms.FileField(
        required=False,
        label="RIB ou RIP",
        help_text="Uniquement si modifié (format PDF uniquement)",
        widget=forms.FileInput(
            attrs={
                "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                "accept": ".pdf",
            }
        ),
    )
    doc_pv_ag = forms.FileField(
        required=False,
        label="Procès-verbal d'Assemblée Générale 2025",
        help_text="Si non transmis précédemment (format PDF uniquement)",
        widget=forms.FileInput(
            attrs={
                "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                "accept": ".pdf",
            }
        ),
    )

    class Meta:
        model = SubventionRequest
        fields = [
            # Section 3: Encadrement
            "instructor_last_name",
            "instructor_first_name",
            "instructor_registered_jeunesse_sport",
            # Section 4: Adhérents
            "young_members_count",
            "adult_members_count",
            # Section 5: Cotisation
            "membership_fee",
            "membership_facilities",
            # Section 6: Montant demandé
            "requested_amount",
            # Section 7: Activités
            "activities_2025",
            "projects_2026",
            "observations",
            # Section 9: Signature
            "signature_place",
            "signature_date",
            "president_name",
            "signature_validated",
        ]
        widgets = {
            # Encadrement
            "instructor_last_name": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "placeholder": "Nom du professeur/moniteur",
                }
            ),
            "instructor_first_name": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "placeholder": "Prénom du professeur/moniteur",
                }
            ),
            "instructor_registered_jeunesse_sport": forms.CheckboxInput(
                attrs={
                    "class": "w-5 h-5 text-primary-500 border-gray-300 rounded focus:ring-primary-500",
                }
            ),
            # Adhérents
            "young_members_count": forms.NumberInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "min": "0",
                }
            ),
            "adult_members_count": forms.NumberInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "min": "0",
                }
            ),
            # Cotisation
            "membership_fee": forms.NumberInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "step": "0.01",
                    "min": "0",
                }
            ),
            "membership_facilities": forms.Textarea(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "rows": 3,
                    "placeholder": "Famille nombreuse, difficultés financières, etc.",
                }
            ),
            # Montant demandé
            "requested_amount": forms.NumberInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "step": "0.01",
                    "min": "0",
                }
            ),
            # Activités
            "activities_2025": forms.Textarea(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "rows": 5,
                    "placeholder": "Décrivez les activités réalisées en 2025...",
                }
            ),
            "projects_2026": forms.Textarea(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "rows": 5,
                    "placeholder": "Décrivez vos projets pour 2026...",
                }
            ),
            "observations": forms.Textarea(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "rows": 4,
                    "placeholder": "Observations éventuelles...",
                }
            ),
            # Signature
            "signature_place": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "placeholder": "Lieu de signature",
                }
            ),
            "signature_date": forms.DateInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "type": "date",
                }
            ),
            "president_name": forms.TextInput(
                attrs={
                    "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                    "placeholder": "Nom et prénom du président",
                }
            ),
            "signature_validated": forms.CheckboxInput(
                attrs={
                    "class": "w-5 h-5 text-primary-500 border-gray-300 rounded focus:ring-primary-500",
                }
            ),
        }

    def __init__(self, *args, period=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.period = period
        if period:
            self.fields[
                "requested_amount"
            ].help_text = f"Montant maximum: {period.max_amount} €"

    def clean_requested_amount(self):
        amount = self.cleaned_data.get("requested_amount")
        if self.period and amount:
            if amount > self.period.max_amount:
                raise ValidationError(
                    f"Le montant demandé ne peut pas dépasser {self.period.max_amount} €"
                )
        return amount

    def clean_signature_validated(self):
        validated = self.cleaned_data.get("signature_validated")
        if not validated:
            raise ValidationError(
                "Vous devez valider la signature pour soumettre la demande."
            )
        return validated

    def _validate_pdf(self, file, field_name):
        """Vérifie que le fichier est bien un PDF."""
        if file:
            # Vérifier l'extension
            if not file.name.lower().endswith(".pdf"):
                raise ValidationError(
                    f"Le fichier doit obligatoirement être au format PDF."
                )
            # Vérifier le type MIME
            if file.content_type != "application/pdf":
                raise ValidationError(
                    f"Le fichier doit obligatoirement être au format PDF."
                )
        return file

    def clean_doc_comptes(self):
        return self._validate_pdf(self.cleaned_data.get("doc_comptes"), "doc_comptes")

    def clean_doc_assurance(self):
        return self._validate_pdf(
            self.cleaned_data.get("doc_assurance"), "doc_assurance"
        )

    def clean_doc_statuts(self):
        return self._validate_pdf(self.cleaned_data.get("doc_statuts"), "doc_statuts")

    def clean_doc_rib(self):
        return self._validate_pdf(self.cleaned_data.get("doc_rib"), "doc_rib")

    def clean_doc_pv_ag(self):
        return self._validate_pdf(self.cleaned_data.get("doc_pv_ag"), "doc_pv_ag")

    def clean(self):
        cleaned_data = super().clean()

        # Vérifier que les documents obligatoires sont présents
        if not self.instance.pk:  # Nouvelle demande
            if not cleaned_data.get("doc_comptes"):
                self.add_error("doc_comptes", "Le cahier de comptes est obligatoire.")
            if not cleaned_data.get("doc_assurance"):
                self.add_error(
                    "doc_assurance", "L'attestation d'assurance est obligatoire."
                )

        return cleaned_data


class SubventionValidationForm(forms.Form):
    """Formulaire de validation/rejet d'une demande par l'admin."""

    ACTION_VALIDATE = "validate"
    ACTION_REJECT = "reject"

    ACTION_CHOICES = [
        (ACTION_VALIDATE, "Valider la demande"),
        (ACTION_REJECT, "Refuser la demande"),
    ]

    action = forms.ChoiceField(
        choices=ACTION_CHOICES,
        widget=forms.RadioSelect(
            attrs={
                "class": "w-4 h-4 text-primary-500 border-gray-300 focus:ring-primary-500",
            }
        ),
        label="Action",
    )
    rejection_reason = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "w-full px-4 py-3 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all",
                "rows": 4,
                "placeholder": "Motif du refus (obligatoire en cas de refus)",
            }
        ),
        label="Motif du refus",
    )

    def clean(self):
        cleaned_data = super().clean()
        action = cleaned_data.get("action")
        rejection_reason = cleaned_data.get("rejection_reason")

        if action == self.ACTION_REJECT and not rejection_reason:
            raise ValidationError("Vous devez indiquer un motif de refus.")

        return cleaned_data
