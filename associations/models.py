from django.db import models
from django.core.validators import RegexValidator
from django.urls import reverse
from django.utils import timezone
from django.conf import settings


class Category(models.Model):
    """Catégorie d'association (Sport, Culture, etc.)."""

    name = models.CharField(max_length=100, unique=True, verbose_name="Nom")
    description = models.TextField(blank=True, verbose_name="Description")
    order = models.PositiveIntegerField(default=0, verbose_name="Ordre d'affichage")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"

    def __str__(self) -> str:
        return self.name


class Association(models.Model):
    """Représente une association avec son SIRET unique."""

    # Statuts de l'association
    STATUS_PENDING = "pending"
    STATUS_ACTIVE = "active"
    STATUS_SUSPENDED = "suspended"
    STATUS_ARCHIVED = "archived"

    STATUS_CHOICES = [
        (STATUS_PENDING, "En attente de validation"),
        (STATUS_ACTIVE, "Active"),
        (STATUS_SUSPENDED, "Suspendue"),
        (STATUS_ARCHIVED, "Archivée"),
    ]

    # Validation SIRET : exactement 14 chiffres
    siret_validator = RegexValidator(
        regex=r"^\d{14}$", message="Le SIRET doit contenir exactement 14 chiffres."
    )

    siret = models.CharField(
        max_length=14,
        unique=True,
        validators=[siret_validator],
        verbose_name="SIRET",
        help_text="Numéro SIRET de 14 chiffres",
    )
    name = models.CharField(max_length=200, verbose_name="Nom de l'association")
    description = models.TextField(verbose_name="Description")
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="associations",
        verbose_name="Catégorie",
    )

    # Contact
    address = models.TextField(verbose_name="Adresse")
    email = models.EmailField(verbose_name="Email de contact")
    phone = models.CharField(max_length=20, verbose_name="Téléphone")

    # Président (temporairement nullable pour migration)
    president_first_name = models.CharField(
        max_length=100, null=True, blank=True, verbose_name="Prénom du président"
    )
    president_last_name = models.CharField(
        max_length=100, null=True, blank=True, verbose_name="Nom du président"
    )
    president_email = models.EmailField(
        null=True, blank=True, verbose_name="Email du président"
    )
    president_phone = models.CharField(
        max_length=20, null=True, blank=True, verbose_name="Téléphone du président"
    )

    # Trésorier (temporairement nullable pour migration)
    tresorier_first_name = models.CharField(
        max_length=100, null=True, blank=True, verbose_name="Prénom du trésorier"
    )
    tresorier_last_name = models.CharField(
        max_length=100, null=True, blank=True, verbose_name="Nom du trésorier"
    )
    tresorier_email = models.EmailField(
        null=True, blank=True, verbose_name="Email du trésorier"
    )
    tresorier_phone = models.CharField(
        max_length=20, null=True, blank=True, verbose_name="Téléphone du trésorier"
    )

    # Trésorier adjoint (optionnel)
    tresorier_adj_first_name = models.CharField(
        max_length=100, blank=True, verbose_name="Prénom du trésorier adjoint"
    )
    tresorier_adj_last_name = models.CharField(
        max_length=100, blank=True, verbose_name="Nom du trésorier adjoint"
    )
    tresorier_adj_email = models.EmailField(
        blank=True, verbose_name="Email du trésorier adjoint"
    )
    tresorier_adj_phone = models.CharField(
        max_length=20, blank=True, verbose_name="Téléphone du trésorier adjoint"
    )

    # Secrétaire (temporairement nullable pour migration)
    secretaire_first_name = models.CharField(
        max_length=100, null=True, blank=True, verbose_name="Prénom du secrétaire"
    )
    secretaire_last_name = models.CharField(
        max_length=100, null=True, blank=True, verbose_name="Nom du secrétaire"
    )
    secretaire_email = models.EmailField(
        null=True, blank=True, verbose_name="Email du secrétaire"
    )
    secretaire_phone = models.CharField(
        max_length=20, null=True, blank=True, verbose_name="Téléphone du secrétaire"
    )

    # Secrétaire adjoint (optionnel)
    secretaire_adj_first_name = models.CharField(
        max_length=100, blank=True, verbose_name="Prénom du secrétaire adjoint"
    )
    secretaire_adj_last_name = models.CharField(
        max_length=100, blank=True, verbose_name="Nom du secrétaire adjoint"
    )
    secretaire_adj_email = models.EmailField(
        blank=True, verbose_name="Email du secrétaire adjoint"
    )
    secretaire_adj_phone = models.CharField(
        max_length=20, blank=True, verbose_name="Téléphone du secrétaire adjoint"
    )

    # Optionnels
    website = models.URLField(blank=True, verbose_name="Site web")

    # Statut et gestion
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
        verbose_name="Statut",
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    validated_at = models.DateTimeField(
        null=True, blank=True, verbose_name="Date de validation"
    )
    validated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="validated_associations",
        verbose_name="Validé par",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Association"
        verbose_name_plural = "Associations"
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["category", "status"]),
        ]

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self):
        return reverse("associations:detail", kwargs={"pk": self.pk})

    @property
    def is_active(self) -> bool:
        """Retourne True si l'association est active."""
        return self.status == self.STATUS_ACTIVE

    @property
    def is_pending(self) -> bool:
        """Retourne True si l'association est en attente de validation."""
        return self.status == self.STATUS_PENDING

    def get_president(self):
        """Retourne le président actuel de l'association."""
        if self.president_first_name and self.president_last_name:
            return f"{self.president_first_name} {self.president_last_name}"
        elif self.president_last_name:
            return self.president_last_name
        elif self.president_first_name:
            return self.president_first_name
        return None

    def validate(self, admin_user):
        """Valide l'association par un administrateur."""
        self.status = self.STATUS_ACTIVE
        self.validated_at = timezone.now()
        self.validated_by = admin_user
        self.save()

    def get_office_members(self):
        """Retourne la liste des membres du bureau avec leurs informations."""
        members = []

        def get_full_name(first_name, last_name):
            """Helper pour concaténer prénom et nom."""
            parts = []
            if first_name:
                parts.append(first_name)
            if last_name:
                parts.append(last_name)
            return " ".join(parts) if parts else None

        # Président (si renseigné)
        president_name = get_full_name(
            self.president_first_name, self.president_last_name
        )
        if president_name:
            members.append(
                {
                    "role": "Président",
                    "name": president_name,
                    "email": self.president_email or "",
                    "phone": self.president_phone or "",
                }
            )

        # Trésorier (si renseigné)
        tresorier_name = get_full_name(
            self.tresorier_first_name, self.tresorier_last_name
        )
        if tresorier_name:
            members.append(
                {
                    "role": "Trésorier",
                    "name": tresorier_name,
                    "email": self.tresorier_email or "",
                    "phone": self.tresorier_phone or "",
                }
            )

        # Secrétaire (si renseigné)
        secretaire_name = get_full_name(
            self.secretaire_first_name, self.secretaire_last_name
        )
        if secretaire_name:
            members.append(
                {
                    "role": "Secrétaire",
                    "name": secretaire_name,
                    "email": self.secretaire_email or "",
                    "phone": self.secretaire_phone or "",
                }
            )

        # Trésorier adjoint (si renseigné)
        tresorier_adj_name = get_full_name(
            self.tresorier_adj_first_name, self.tresorier_adj_last_name
        )
        if tresorier_adj_name:
            members.append(
                {
                    "role": "Trésorier adjoint",
                    "name": tresorier_adj_name,
                    "email": self.tresorier_adj_email or "",
                    "phone": self.tresorier_adj_phone or "",
                }
            )

        # Secrétaire adjoint (si renseigné)
        secretaire_adj_name = get_full_name(
            self.secretaire_adj_first_name, self.secretaire_adj_last_name
        )
        if secretaire_adj_name:
            members.append(
                {
                    "role": "Secrétaire adjoint",
                    "name": secretaire_adj_name,
                    "email": self.secretaire_adj_email or "",
                    "phone": self.secretaire_adj_phone or "",
                }
            )

        return members


# Les anciens modèles AssociationMembership, TransferRequest, JoinRequest et AssociationHistory
# ont été supprimés car la gestion des membres se fait maintenant via des champs directement
# dans le modèle Association.
