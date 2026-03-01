from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.files.storage import FileSystemStorage
from django.urls import reverse
from django.utils import timezone


class SubventionPeriod(models.Model):
    """Période de demande de subvention."""

    STATUS_DRAFT = "draft"
    STATUS_OPEN = "open"
    STATUS_CLOSED = "closed"

    STATUS_CHOICES = [
        (STATUS_DRAFT, "Brouillon"),
        (STATUS_OPEN, "Ouverte"),
        (STATUS_CLOSED, "Fermée"),
    ]

    year = models.PositiveIntegerField(
        verbose_name="Année de subvention",
        validators=[MinValueValidator(2024), MaxValueValidator(2100)],
        unique=True,
    )
    title = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(blank=True, verbose_name="Description")

    start_date = models.DateTimeField(verbose_name="Date d'ouverture")
    end_date = models.DateTimeField(verbose_name="Date de fermeture")

    max_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Montant maximum par demande",
        help_text="Montant maximum autorisé pour chaque demande",
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_DRAFT,
        verbose_name="Statut",
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_periods",
        verbose_name="Créé par",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-year", "-created_at"]
        verbose_name = "Période de subvention"
        verbose_name_plural = "Périodes de subvention"

    def __str__(self):
        return f"{self.title} ({self.year})"

    def get_absolute_url(self):
        return reverse("subventions:admin_request_list", kwargs={"period_pk": self.pk})

    @property
    def is_open(self):
        """Vérifie si la période est actuellement ouverte."""
        now = timezone.now()
        return (
            self.status == self.STATUS_OPEN and self.start_date <= now <= self.end_date
        )

    @property
    def total_requested(self):
        """Montant total demandé pour cette période."""
        return (
            self.requests.aggregate(total=models.Sum("requested_amount"))["total"] or 0
        )

    @property
    def total_validated(self):
        """Montant total validé pour cette période."""
        return (
            self.requests.filter(status=SubventionRequest.STATUS_VALIDATED).aggregate(
                total=models.Sum("requested_amount")
            )["total"]
            or 0
        )


class SubventionRequest(models.Model):
    """Demande de subvention par association."""

    STATUS_PENDING = "pending"
    STATUS_VALIDATED = "validated"
    STATUS_REJECTED = "rejected"

    STATUS_CHOICES = [
        (STATUS_PENDING, "En attente"),
        (STATUS_VALIDATED, "Validée"),
        (STATUS_REJECTED, "Refusée"),
    ]

    period = models.ForeignKey(
        SubventionPeriod,
        on_delete=models.CASCADE,
        related_name="requests",
        verbose_name="Période",
    )
    association = models.ForeignKey(
        "associations.Association",
        on_delete=models.CASCADE,
        related_name="subvention_requests",
        verbose_name="Association",
    )

    # Section 3: Encadrement (optionnel)
    instructor_last_name = models.CharField(
        max_length=100,
        verbose_name="Nom du professeur/moniteur",
        blank=True,
        default="",
    )
    instructor_first_name = models.CharField(
        max_length=100,
        verbose_name="Prénom du professeur/moniteur",
        blank=True,
        default="",
    )
    instructor_registered_jeunesse_sport = models.BooleanField(
        default=False,
        verbose_name="Inscrit à Jeunesse et Sport",
    )

    # Section 4: Adhérents
    young_members_count = models.PositiveIntegerField(
        verbose_name="Nombre de jeunes (-18 ans)",
        default=0,
    )
    adult_members_count = models.PositiveIntegerField(
        verbose_name="Nombre d'adultes",
        default=0,
    )

    @property
    def total_members(self):
        return self.young_members_count + self.adult_members_count

    # Section 5: Cotisation
    membership_fee = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name="Prix de la licence/cotisation",
    )
    membership_facilities = models.TextField(
        blank=True,
        verbose_name="Facilités accordées",
        help_text="Famille nombreuse, difficultés financières, etc.",
    )

    # Section 6: Montant demandé
    requested_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Montant de la subvention demandée",
    )

    # Section 7: Compte rendu d'activité
    activities_2025 = models.TextField(
        verbose_name="Activités réalisées (année 2025)",
        help_text="Détaillez les activités réalisées l'année précédente",
    )
    projects_2026 = models.TextField(
        verbose_name="Projets prévus (année 2026)",
        help_text="Détaillez vos projets pour l'année à venir",
    )
    observations = models.TextField(
        blank=True,
        verbose_name="Observations",
    )

    # Section 9: Signature
    signature_place = models.CharField(
        max_length=200,
        verbose_name="Lieu",
    )
    signature_date = models.DateField(
        verbose_name="Date",
    )
    president_name = models.CharField(
        max_length=200,
        verbose_name="Nom du/de la Président(e)",
    )
    signature_validated = models.BooleanField(
        default=False,
        verbose_name="Signature validée",
        help_text="Cochez pour valider la signature électronique",
    )

    # Statut et gestion
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        verbose_name="Statut",
    )
    validated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="validated_requests",
        verbose_name="Validé par",
    )
    validated_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Date de validation",
    )
    rejection_reason = models.TextField(
        blank=True,
        verbose_name="Motif de refus",
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Demande de subvention"
        verbose_name_plural = "Demandes de subvention"
        unique_together = ["period", "association"]

    def __str__(self):
        return f"Demande {self.association.name} - {self.period.year}"

    def get_absolute_url(self):
        return reverse("subventions:request_detail", kwargs={"pk": self.pk})

    def validate(self, admin_user):
        """Valide la demande."""
        self.status = self.STATUS_VALIDATED
        self.validated_by = admin_user
        self.validated_at = timezone.now()
        self.save()

    def reject(self, admin_user, reason=""):
        """Refuse la demande."""
        self.status = self.STATUS_REJECTED
        self.validated_by = admin_user
        self.validated_at = timezone.now()
        self.rejection_reason = reason
        self.save()


class SubventionDocument(models.Model):
    """Documents joints à une demande de subvention."""

    DOC_TYPE_COMPTES = "comptes"
    DOC_TYPE_ASSURANCE = "assurance"
    DOC_TYPE_STATUTS = "statuts"
    DOC_TYPE_RIB = "rib"
    DOC_TYPE_PV_AG = "pv_ag"

    DOC_TYPE_CHOICES = [
        (DOC_TYPE_COMPTES, "Cahier de comptes"),
        (DOC_TYPE_ASSURANCE, "Attestation d'assurance"),
        (DOC_TYPE_STATUTS, "Statuts de l'association"),
        (DOC_TYPE_RIB, "RIB ou RIP"),
        (DOC_TYPE_PV_AG, "Procès-verbal d'Assemblée Générale 2025"),
    ]

    REQUIRED_DOCS = [DOC_TYPE_COMPTES, DOC_TYPE_ASSURANCE]

    request = models.ForeignKey(
        SubventionRequest,
        on_delete=models.CASCADE,
        related_name="documents",
        verbose_name="Demande",
    )
    document_type = models.CharField(
        max_length=20,
        choices=DOC_TYPE_CHOICES,
        verbose_name="Type de document",
    )
    file = models.FileField(
        upload_to="subventions/%Y/%m/%d/",
        verbose_name="Fichier",
        storage=FileSystemStorage(location=settings.SUBVENTION_FILES_ROOT),
    )
    original_name = models.CharField(
        max_length=255,
        verbose_name="Nom original",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["document_type", "-uploaded_at"]
        verbose_name = "Document de subvention"
        verbose_name_plural = "Documents de subvention"

    def __str__(self):
        return f"{self.get_document_type_display()} - {self.request}"
