from django import forms
from django.contrib.auth.forms import (
    UserCreationForm,
    AuthenticationForm,
    PasswordResetForm,
    SetPasswordForm,
    PasswordChangeForm,
)
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class UserRegistrationForm(UserCreationForm):
    """Formulaire d'inscription personnalisé."""

    first_name = forms.CharField(
        max_length=150,
        required=True,
        label=_("Prénom"),
        widget=forms.TextInput(
            attrs={"placeholder": "Votre prénom", "autocomplete": "given-name"}
        ),
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        label=_("Nom"),
        widget=forms.TextInput(
            attrs={"placeholder": "Votre nom", "autocomplete": "family-name"}
        ),
    )
    email = forms.EmailField(
        required=True,
        label=_("Email"),
        widget=forms.EmailInput(
            attrs={"placeholder": "votre@email.com", "autocomplete": "email"}
        ),
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "password1", "password2")

    def clean_email(self):
        """Vérifie que l'email n'est pas déjà utilisé."""
        email = self.cleaned_data.get("email")
        if User.objects.filter(email=email).exists():
            raise ValidationError(_("Cet email est déjà utilisé."))
        return email


class UserLoginForm(AuthenticationForm):
    """Formulaire de connexion personnalisé."""

    username = forms.EmailField(
        label=_("Email"),
        widget=forms.EmailInput(
            attrs={"placeholder": "votre@email.com", "autocomplete": "email"}
        ),
    )


class UserProfileForm(forms.ModelForm):
    """Formulaire de mise à jour du profil."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        widgets = {
            "first_name": forms.TextInput(
                attrs={"placeholder": "Votre prénom", "autocomplete": "given-name"}
            ),
            "last_name": forms.TextInput(
                attrs={"placeholder": "Votre nom", "autocomplete": "family-name"}
            ),
            "email": forms.EmailInput(
                attrs={"placeholder": "votre@email.com", "autocomplete": "email"}
            ),
        }

    def clean_email(self):
        """Vérifie que le nouvel email n'est pas déjà utilisé par un autre utilisateur."""
        email = self.cleaned_data.get("email")
        if User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError(_("Cet email est déjà utilisé par un autre compte."))
        return email


class UserPasswordResetForm(PasswordResetForm):
    """Formulaire de réinitialisation du mot de passe."""

    email = forms.EmailField(
        label=_("Email"),
        widget=forms.EmailInput(
            attrs={"placeholder": "votre@email.com", "autocomplete": "email"}
        ),
    )


class UserSetPasswordForm(SetPasswordForm):
    """Formulaire de définition du nouveau mot de passe."""

    pass


class UserPasswordChangeForm(PasswordChangeForm):
    """Formulaire de changement de mot de passe."""

    pass
