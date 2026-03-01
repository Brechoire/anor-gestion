from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    """
    Modèle User personnalisé utilisant l'email comme identifiant.
    """

    email = models.EmailField(
        _("email address"),
        unique=True,
        help_text=_("Requis. Une adresse email valide."),
    )
    first_name = models.CharField(
        _("first name"),
        max_length=150,
        blank=True,
        help_text=_("Optionnel. Votre prénom."),
    )
    last_name = models.CharField(
        _("last name"),
        max_length=150,
        blank=True,
        help_text=_("Optionnel. Votre nom de famille."),
    )
    is_staff = models.BooleanField(
        _("staff status"),
        default=False,
        help_text=_("Détermine si l'utilisateur peut accéder à l'admin."),
    )
    is_active = models.BooleanField(
        _("active"), default=True, help_text=_("Détermine si le compte est actif.")
    )
    date_joined = models.DateTimeField(_("date joined"), default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")
        ordering = ["-date_joined"]

    def __str__(self):
        return self.email

    def get_full_name(self):
        """Retourne le nom complet (prénom + nom)."""
        full_name = f"{self.first_name} {self.last_name}".strip()
        return full_name

    def get_short_name(self):
        """Retourne le prénom."""
        return self.first_name
