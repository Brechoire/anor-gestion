from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import views as auth_views
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DetailView, UpdateView, DeleteView

from .forms import (
    UserRegistrationForm,
    UserLoginForm,
    UserProfileForm,
    UserPasswordResetForm,
    UserSetPasswordForm,
    UserPasswordChangeForm,
)


class RegisterView(CreateView):
    """Vue d'inscription."""

    form_class = UserRegistrationForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("accounts:login")

    def dispatch(self, request, *args, **kwargs):
        """Redirige les utilisateurs déjà connectés."""
        if request.user.is_authenticated:
            return redirect("accounts:profile")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """Connecte l'utilisateur après l'inscription."""
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, _("Inscription réussie ! Bienvenue."))
        return redirect("accounts:profile")


class CustomLoginView(auth_views.LoginView):
    """Vue de connexion personnalisée."""

    form_class = UserLoginForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        """Redirige vers le profil après connexion."""
        messages.success(self.request, _("Connexion réussie !"))
        return reverse_lazy("accounts:profile")


class CustomLogoutView(auth_views.LogoutView):
    """Vue de déconnexion personnalisée."""

    template_name = "accounts/logout.html"

    def dispatch(self, request, *args, **kwargs):
        """Affiche un message de déconnexion."""
        if request.user.is_authenticated:
            messages.info(request, _("Vous êtes déconnecté."))
        return super().dispatch(request, *args, **kwargs)


class ProfileView(LoginRequiredMixin, DetailView):
    """Vue du profil utilisateur."""

    template_name = "accounts/profile.html"

    def get_object(self):
        """Retourne l'utilisateur connecté."""
        return self.request.user


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Vue de mise à jour du profil."""

    form_class = UserProfileForm
    template_name = "accounts/profile_edit.html"
    success_url = reverse_lazy("accounts:profile")

    def get_object(self):
        """Retourne l'utilisateur connecté."""
        return self.request.user

    def form_valid(self, form):
        """Affiche un message de succès."""
        messages.success(self.request, _("Profil mis à jour avec succès !"))
        return super().form_valid(form)


class ProfileDeleteView(LoginRequiredMixin, DeleteView):
    """Vue de suppression du compte utilisateur."""

    template_name = "accounts/profile_delete.html"
    success_url = reverse_lazy("home")

    def get_object(self):
        """Retourne l'utilisateur connecté."""
        return self.request.user

    def delete(self, request, *args, **kwargs):
        """Déconnecte l'utilisateur avant suppression."""
        messages.warning(request, _("Votre compte a été supprimé."))
        logout(request)
        return super().delete(request, *args, **kwargs)


class CustomPasswordChangeView(LoginRequiredMixin, auth_views.PasswordChangeView):
    """Vue de changement de mot de passe."""

    form_class = UserPasswordChangeForm
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("accounts:password_change_done")


class CustomPasswordResetView(auth_views.PasswordResetView):
    """Vue de demande de réinitialisation de mot de passe."""

    form_class = UserPasswordResetForm
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/password_reset_email.html"
    subject_template_name = "accounts/password_reset_subject.txt"
    success_url = reverse_lazy("accounts:password_reset_done")

    def form_valid(self, form):
        """Affiche un message de succès."""
        messages.success(
            self.request,
            _(
                "Si un compte existe avec cet email, vous recevrez un email de réinitialisation."
            ),
        )
        return super().form_valid(form)


class CustomPasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    """Vue de confirmation de réinitialisation de mot de passe."""

    form_class = UserSetPasswordForm
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")

    def form_valid(self, form):
        """Affiche un message de succès."""
        messages.success(
            self.request, _("Votre mot de passe a été réinitialisé avec succès !")
        )
        return super().form_valid(form)
