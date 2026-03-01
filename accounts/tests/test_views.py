"""
Tests pour les vues de l'app accounts.
Approche TDD.
"""

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.mark.django_db
class TestRegisterView:
    """Tests de la vue d'inscription."""

    def test_register_view_get(self, client):
        """Test l'affichage du formulaire d'inscription."""
        response = client.get(reverse("accounts:register"))
        assert response.status_code == 200
        assert "form" in response.context

    def test_register_view_post_success(self, client):
        """Test l'inscription réussie."""
        data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password1": "testpass123",
            "password2": "testpass123",
        }
        response = client.post(reverse("accounts:register"), data)

        assert response.status_code == 302  # Redirection après succès
        assert User.objects.filter(email="john@example.com").exists()

    def test_register_view_redirects_if_authenticated(self, client):
        """Test que les utilisateurs connectés sont redirigés."""
        user = User.objects.create_user(email="test@example.com", password="pass123")
        client.force_login(user)

        response = client.get(reverse("accounts:register"))
        assert response.status_code == 302


@pytest.mark.django_db
class TestLoginView:
    """Tests de la vue de connexion."""

    def test_login_view_get(self, client):
        """Test l'affichage du formulaire de connexion."""
        response = client.get(reverse("accounts:login"))
        assert response.status_code == 200

    def test_login_view_post_success(self, client):
        """Test la connexion réussie."""
        User.objects.create_user(email="test@example.com", password="pass123")

        data = {"username": "test@example.com", "password": "pass123"}
        response = client.post(reverse("accounts:login"), data)

        assert response.status_code == 302


@pytest.mark.django_db
class TestProfileView:
    """Tests de la vue du profil."""

    def test_profile_view_requires_login(self, client):
        """Test que la vue du profil nécessite une connexion."""
        response = client.get(reverse("accounts:profile"))
        assert response.status_code == 302  # Redirection vers login

    def test_profile_view_accessible_when_logged_in(self, client):
        """Test que le profil est accessible quand connecté."""
        user = User.objects.create_user(email="test@example.com", password="pass123")
        client.force_login(user)

        response = client.get(reverse("accounts:profile"))
        assert response.status_code == 200
        assert response.context["user"] == user


@pytest.mark.django_db
class TestProfileUpdateView:
    """Tests de la vue de mise à jour du profil."""

    def test_profile_update_requires_login(self, client):
        """Test que la mise à jour nécessite une connexion."""
        response = client.get(reverse("accounts:profile_edit"))
        assert response.status_code == 302

    def test_profile_update_success(self, client):
        """Test la mise à jour réussie du profil."""
        user = User.objects.create_user(
            email="test@example.com", password="pass123", first_name="Old"
        )
        client.force_login(user)

        data = {"first_name": "New", "last_name": "Name", "email": "test@example.com"}
        response = client.post(reverse("accounts:profile_edit"), data)

        assert response.status_code == 302
        user.refresh_from_db()
        assert user.first_name == "New"


@pytest.mark.django_db
class TestProfileDeleteView:
    """Tests de la vue de suppression du profil."""

    def test_profile_delete_requires_login(self, client):
        """Test que la suppression nécessite une connexion."""
        response = client.get(reverse("accounts:profile_delete"))
        assert response.status_code == 302

    def test_profile_delete_success(self, client):
        """Test la suppression réussie du compte."""
        user = User.objects.create_user(email="test@example.com", password="pass123")
        client.force_login(user)

        response = client.post(reverse("accounts:profile_delete"))

        assert response.status_code == 302
        assert not User.objects.filter(email="test@example.com").exists()


@pytest.mark.django_db
class TestPasswordResetViews:
    """Tests des vues de réinitialisation de mot de passe."""

    def test_password_reset_view_get(self, client):
        """Test l'affichage de la vue de réinitialisation."""
        response = client.get(reverse("accounts:password_reset"))
        assert response.status_code == 200

    def test_password_reset_done_view(self, client):
        """Test la vue de confirmation d'envoi d'email."""
        response = client.get(reverse("accounts:password_reset_done"))
        assert response.status_code == 200


@pytest.mark.django_db
class TestLogoutView:
    """Tests de la vue de déconnexion."""

    def test_logout_success(self, client):
        """Test la déconnexion réussie."""
        user = User.objects.create_user(email="test@example.com", password="pass123")
        client.force_login(user)

        response = client.post(reverse("accounts:logout"))

        # La déconnexion redirige vers la page de login (LOGOUT_REDIRECT_URL)
        assert response.status_code == 302
