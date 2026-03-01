from django import forms
from django.core.exceptions import ValidationError
from .models import Association, Category


class AssociationCreateForm(forms.ModelForm):
    """Formulaire de création d'une association."""

    class Meta:
        model = Association
        fields = [
            "siret",
            "name",
            "category",
            "description",
            "address",
            "email",
            "phone",
            "website",
            # Président
            "president_first_name",
            "president_last_name",
            "president_email",
            "president_phone",
            # Trésorier
            "tresorier_first_name",
            "tresorier_last_name",
            "tresorier_email",
            "tresorier_phone",
            # Trésorier adjoint
            "tresorier_adj_first_name",
            "tresorier_adj_last_name",
            "tresorier_adj_email",
            "tresorier_adj_phone",
            # Secrétaire
            "secretaire_first_name",
            "secretaire_last_name",
            "secretaire_email",
            "secretaire_phone",
            # Secrétaire adjoint
            "secretaire_adj_first_name",
            "secretaire_adj_last_name",
            "secretaire_adj_email",
            "secretaire_adj_phone",
        ]
        widgets = {
            "siret": forms.TextInput(
                attrs={
                    "placeholder": "12345678901234",
                    "maxlength": "14",
                }
            ),
            "name": forms.TextInput(attrs={"placeholder": "Nom de votre association"}),
            "description": forms.Textarea(
                attrs={"rows": 5, "placeholder": "Décrivez votre association..."}
            ),
            "address": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Adresse complète"}
            ),
            "email": forms.EmailInput(attrs={"placeholder": "contact@association.fr"}),
            "phone": forms.TextInput(attrs={"placeholder": "01 23 45 67 89"}),
            "website": forms.URLInput(
                attrs={"placeholder": "https://www.association.fr"}
            ),
            # Président
            "president_first_name": forms.TextInput(attrs={"placeholder": "Prénom"}),
            "president_last_name": forms.TextInput(attrs={"placeholder": "Nom"}),
            "president_email": forms.EmailInput(
                attrs={"placeholder": "president@association.fr"}
            ),
            "president_phone": forms.TextInput(attrs={"placeholder": "01 23 45 67 89"}),
            # Trésorier
            "tresorier_first_name": forms.TextInput(attrs={"placeholder": "Prénom"}),
            "tresorier_last_name": forms.TextInput(attrs={"placeholder": "Nom"}),
            "tresorier_email": forms.EmailInput(
                attrs={"placeholder": "tresorier@association.fr"}
            ),
            "tresorier_phone": forms.TextInput(attrs={"placeholder": "01 23 45 67 89"}),
            # Trésorier adjoint
            "tresorier_adj_first_name": forms.TextInput(
                attrs={"placeholder": "Prénom (optionnel)"}
            ),
            "tresorier_adj_last_name": forms.TextInput(
                attrs={"placeholder": "Nom (optionnel)"}
            ),
            "tresorier_adj_email": forms.EmailInput(
                attrs={"placeholder": "tresorier.adj@association.fr"}
            ),
            "tresorier_adj_phone": forms.TextInput(
                attrs={"placeholder": "01 23 45 67 89"}
            ),
            # Secrétaire
            "secretaire_first_name": forms.TextInput(attrs={"placeholder": "Prénom"}),
            "secretaire_last_name": forms.TextInput(attrs={"placeholder": "Nom"}),
            "secretaire_email": forms.EmailInput(
                attrs={"placeholder": "secretaire@association.fr"}
            ),
            "secretaire_phone": forms.TextInput(
                attrs={"placeholder": "01 23 45 67 89"}
            ),
            # Secrétaire adjoint
            "secretaire_adj_first_name": forms.TextInput(
                attrs={"placeholder": "Prénom (optionnel)"}
            ),
            "secretaire_adj_last_name": forms.TextInput(
                attrs={"placeholder": "Nom (optionnel)"}
            ),
            "secretaire_adj_email": forms.EmailInput(
                attrs={"placeholder": "secretaire.adj@association.fr"}
            ),
            "secretaire_adj_phone": forms.TextInput(
                attrs={"placeholder": "01 23 45 67 89"}
            ),
        }
        labels = {
            "siret": "SIRET",
            "name": "Nom de l'association",
            "category": "Catégorie",
            "description": "Description",
            "address": "Adresse",
            "email": "Email de contact",
            "phone": "Téléphone",
            "website": "Site web (optionnel)",
            # Président
            "president_first_name": "Prénom du président",
            "president_last_name": "Nom du président",
            "president_email": "Email du président",
            "president_phone": "Téléphone du président",
            # Trésorier
            "tresorier_first_name": "Prénom du trésorier",
            "tresorier_last_name": "Nom du trésorier",
            "tresorier_email": "Email du trésorier",
            "tresorier_phone": "Téléphone du trésorier",
            # Trésorier adjoint
            "tresorier_adj_first_name": "Prénom du trésorier adjoint",
            "tresorier_adj_last_name": "Nom du trésorier adjoint",
            "tresorier_adj_email": "Email du trésorier adjoint",
            "tresorier_adj_phone": "Téléphone du trésorier adjoint",
            # Secrétaire
            "secretaire_first_name": "Prénom du secrétaire",
            "secretaire_last_name": "Nom du secrétaire",
            "secretaire_email": "Email du secrétaire",
            "secretaire_phone": "Téléphone du secrétaire",
            # Secrétaire adjoint
            "secretaire_adj_first_name": "Prénom du secrétaire adjoint",
            "secretaire_adj_last_name": "Nom du secrétaire adjoint",
            "secretaire_adj_email": "Email du secrétaire adjoint",
            "secretaire_adj_phone": "Téléphone du secrétaire adjoint",
        }
        help_texts = {
            "siret": "Le numéro SIRET doit contenir exactement 14 chiffres.",
            "website": "Optionnel",
            "tresorier_adj_first_name": "Optionnel",
            "tresorier_adj_last_name": "Optionnel",
            "tresorier_adj_email": "Optionnel",
            "tresorier_adj_phone": "Optionnel",
            "secretaire_adj_first_name": "Optionnel",
            "secretaire_adj_last_name": "Optionnel",
            "secretaire_adj_email": "Optionnel",
            "secretaire_adj_phone": "Optionnel",
        }

    def clean_siret(self):
        """Valide que le SIRET n'existe pas déjà."""
        siret = self.cleaned_data.get("siret")
        if siret:
            siret = siret.strip()
            if Association.objects.filter(siret=siret).exists():
                raise ValidationError("Une association avec ce SIRET existe déjà.")
        return siret


class AssociationUpdateForm(forms.ModelForm):
    """Formulaire de modification d'une association."""

    class Meta:
        model = Association
        fields = [
            "name",
            "category",
            "description",
            "address",
            "email",
            "phone",
            "website",
            # Président
            "president_first_name",
            "president_last_name",
            "president_email",
            "president_phone",
            # Trésorier
            "tresorier_first_name",
            "tresorier_last_name",
            "tresorier_email",
            "tresorier_phone",
            # Trésorier adjoint
            "tresorier_adj_first_name",
            "tresorier_adj_last_name",
            "tresorier_adj_email",
            "tresorier_adj_phone",
            # Secrétaire
            "secretaire_first_name",
            "secretaire_last_name",
            "secretaire_email",
            "secretaire_phone",
            # Secrétaire adjoint
            "secretaire_adj_first_name",
            "secretaire_adj_last_name",
            "secretaire_adj_email",
            "secretaire_adj_phone",
        ]
        widgets = {
            "name": forms.TextInput(),
            "description": forms.Textarea(attrs={"rows": 5}),
            "address": forms.Textarea(attrs={"rows": 3}),
            "email": forms.EmailInput(),
            "phone": forms.TextInput(),
            "website": forms.URLInput(),
            # Président
            "president_first_name": forms.TextInput(),
            "president_last_name": forms.TextInput(),
            "president_email": forms.EmailInput(),
            "president_phone": forms.TextInput(),
            # Trésorier
            "tresorier_first_name": forms.TextInput(),
            "tresorier_last_name": forms.TextInput(),
            "tresorier_email": forms.EmailInput(),
            "tresorier_phone": forms.TextInput(),
            # Trésorier adjoint
            "tresorier_adj_first_name": forms.TextInput(),
            "tresorier_adj_last_name": forms.TextInput(),
            "tresorier_adj_email": forms.EmailInput(),
            "tresorier_adj_phone": forms.TextInput(),
            # Secrétaire
            "secretaire_first_name": forms.TextInput(),
            "secretaire_last_name": forms.TextInput(),
            "secretaire_email": forms.EmailInput(),
            "secretaire_phone": forms.TextInput(),
            # Secrétaire adjoint
            "secretaire_adj_first_name": forms.TextInput(),
            "secretaire_adj_last_name": forms.TextInput(),
            "secretaire_adj_email": forms.EmailInput(),
            "secretaire_adj_phone": forms.TextInput(),
        }
        labels = {
            "name": "Nom",
            "category": "Catégorie",
            "description": "Description",
            "address": "Adresse",
            "email": "Email",
            "phone": "Téléphone",
            "website": "Site web",
            # Président
            "president_first_name": "Prénom du président",
            "president_last_name": "Nom du président",
            "president_email": "Email du président",
            "president_phone": "Téléphone du président",
            # Trésorier
            "tresorier_first_name": "Prénom du trésorier",
            "tresorier_last_name": "Nom du trésorier",
            "tresorier_email": "Email du trésorier",
            "tresorier_phone": "Téléphone du trésorier",
            # Trésorier adjoint
            "tresorier_adj_first_name": "Prénom du trésorier adjoint",
            "tresorier_adj_last_name": "Nom du trésorier adjoint",
            "tresorier_adj_email": "Email du trésorier adjoint",
            "tresorier_adj_phone": "Téléphone du trésorier adjoint",
            # Secrétaire
            "secretaire_first_name": "Prénom du secrétaire",
            "secretaire_last_name": "Nom du secrétaire",
            "secretaire_email": "Email du secrétaire",
            "secretaire_phone": "Téléphone du secrétaire",
            # Secrétaire adjoint
            "secretaire_adj_first_name": "Prénom du secrétaire adjoint",
            "secretaire_adj_last_name": "Nom du secrétaire adjoint",
            "secretaire_adj_email": "Email du secrétaire adjoint",
            "secretaire_adj_phone": "Téléphone du secrétaire adjoint",
        }


class AssociationOfficeForm(forms.ModelForm):
    """Formulaire de gestion des membres du bureau."""

    class Meta:
        model = Association
        fields = [
            # Président
            "president_first_name",
            "president_last_name",
            "president_email",
            "president_phone",
            # Trésorier
            "tresorier_first_name",
            "tresorier_last_name",
            "tresorier_email",
            "tresorier_phone",
            # Trésorier adjoint
            "tresorier_adj_first_name",
            "tresorier_adj_last_name",
            "tresorier_adj_email",
            "tresorier_adj_phone",
            # Secrétaire
            "secretaire_first_name",
            "secretaire_last_name",
            "secretaire_email",
            "secretaire_phone",
            # Secrétaire adjoint
            "secretaire_adj_first_name",
            "secretaire_adj_last_name",
            "secretaire_adj_email",
            "secretaire_adj_phone",
        ]
        widgets = {
            # Président
            "president_first_name": forms.TextInput(attrs={"placeholder": "Prénom"}),
            "president_last_name": forms.TextInput(attrs={"placeholder": "Nom"}),
            "president_email": forms.EmailInput(
                attrs={"placeholder": "president@association.fr"}
            ),
            "president_phone": forms.TextInput(attrs={"placeholder": "01 23 45 67 89"}),
            # Trésorier
            "tresorier_first_name": forms.TextInput(attrs={"placeholder": "Prénom"}),
            "tresorier_last_name": forms.TextInput(attrs={"placeholder": "Nom"}),
            "tresorier_email": forms.EmailInput(
                attrs={"placeholder": "tresorier@association.fr"}
            ),
            "tresorier_phone": forms.TextInput(attrs={"placeholder": "01 23 45 67 89"}),
            # Trésorier adjoint
            "tresorier_adj_first_name": forms.TextInput(
                attrs={"placeholder": "Prénom (optionnel)"}
            ),
            "tresorier_adj_last_name": forms.TextInput(
                attrs={"placeholder": "Nom (optionnel)"}
            ),
            "tresorier_adj_email": forms.EmailInput(
                attrs={"placeholder": "tresorier.adj@association.fr"}
            ),
            "tresorier_adj_phone": forms.TextInput(
                attrs={"placeholder": "01 23 45 67 89"}
            ),
            # Secrétaire
            "secretaire_first_name": forms.TextInput(attrs={"placeholder": "Prénom"}),
            "secretaire_last_name": forms.TextInput(attrs={"placeholder": "Nom"}),
            "secretaire_email": forms.EmailInput(
                attrs={"placeholder": "secretaire@association.fr"}
            ),
            "secretaire_phone": forms.TextInput(
                attrs={"placeholder": "01 23 45 67 89"}
            ),
            # Secrétaire adjoint
            "secretaire_adj_first_name": forms.TextInput(
                attrs={"placeholder": "Prénom (optionnel)"}
            ),
            "secretaire_adj_last_name": forms.TextInput(
                attrs={"placeholder": "Nom (optionnel)"}
            ),
            "secretaire_adj_email": forms.EmailInput(
                attrs={"placeholder": "secretaire.adj@association.fr"}
            ),
            "secretaire_adj_phone": forms.TextInput(
                attrs={"placeholder": "01 23 45 67 89"}
            ),
        }
        labels = {
            # Président
            "president_first_name": "Prénom du président",
            "president_last_name": "Nom du président",
            "president_email": "Email du président",
            "president_phone": "Téléphone du président",
            # Trésorier
            "tresorier_first_name": "Prénom du trésorier",
            "tresorier_last_name": "Nom du trésorier",
            "tresorier_email": "Email du trésorier",
            "tresorier_phone": "Téléphone du trésorier",
            # Trésorier adjoint
            "tresorier_adj_first_name": "Prénom du trésorier adjoint",
            "tresorier_adj_last_name": "Nom du trésorier adjoint",
            "tresorier_adj_email": "Email du trésorier adjoint",
            "tresorier_adj_phone": "Téléphone du trésorier adjoint",
            # Secrétaire
            "secretaire_first_name": "Prénom du secrétaire",
            "secretaire_last_name": "Nom du secrétaire",
            "secretaire_email": "Email du secrétaire",
            "secretaire_phone": "Téléphone du secrétaire",
            # Secrétaire adjoint
            "secretaire_adj_first_name": "Prénom du secrétaire adjoint",
            "secretaire_adj_last_name": "Nom du secrétaire adjoint",
            "secretaire_adj_email": "Email du secrétaire adjoint",
            "secretaire_adj_phone": "Téléphone du secrétaire adjoint",
        }
        help_texts = {
            "tresorier_adj_first_name": "Optionnel",
            "tresorier_adj_last_name": "Optionnel",
            "tresorier_adj_email": "Optionnel",
            "tresorier_adj_phone": "Optionnel",
            "secretaire_adj_first_name": "Optionnel",
            "secretaire_adj_last_name": "Optionnel",
            "secretaire_adj_email": "Optionnel",
            "secretaire_adj_phone": "Optionnel",
        }


class AssociationValidationForm(forms.Form):
    """Formulaire de validation/refus par l'admin."""

    ACTION_VALIDATE = "validate"
    ACTION_REJECT = "reject"

    ACTION_CHOICES = [
        (ACTION_VALIDATE, "Valider"),
        (ACTION_REJECT, "Refuser"),
    ]

    action = forms.ChoiceField(
        label="Action", choices=ACTION_CHOICES, widget=forms.RadioSelect
    )
    comment = forms.CharField(
        label="Commentaire (optionnel)",
        widget=forms.Textarea(attrs={"rows": 3}),
        required=False,
    )
