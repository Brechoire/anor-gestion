"""
Tests pour les formulaires de l'app accounts.
Approche TDD.
"""

import pytest
from django.contrib.auth import get_user_model

from accounts.forms import UserRegistrationForm, UserProfileForm

User = get_user_model()


@pytest.mark.django_db
class TestUserRegistrationForm:
    """Tests du formulaire d'inscription."""

    def test_valid_registration_form(self):
        """Test un formulaire d'inscription valide."""
        form_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password1": "testpass123",
            "password2": "testpass123",
        }
        form = UserRegistrationForm(data=form_data)

        assert form.is_valid()

    def test_invalid_email_already_exists(self):
        """Test que l'email doit être unique."""
        User.objects.create_user(email="john@example.com", password="pass123")

        form_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password1": "testpass123",
            "password2": "testpass123",
        }
        form = UserRegistrationForm(data=form_data)

        assert not form.is_valid()
        assert "email" in form.errors

    def test_password_mismatch(self):
        """Test que les mots de passe doivent correspondre."""
        form_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password1": "testpass123",
            "password2": "differentpass",
        }
        form = UserRegistrationForm(data=form_data)

        assert not form.is_valid()
        assert "password2" in form.errors

    def test_save_creates_user(self):
        """Test que le formulaire crée bien un utilisateur."""
        form_data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john@example.com",
            "password1": "testpass123",
            "password2": "testpass123",
        }
        form = UserRegistrationForm(data=form_data)

        assert form.is_valid()
        user = form.save()

        assert user.email == "john@example.com"
        assert user.first_name == "John"
        assert user.last_name == "Doe"
        assert user.check_password("testpass123")


@pytest.mark.django_db
class TestUserProfileForm:
    """Tests du formulaire de profil."""

    def test_valid_profile_update(self):
        """Test une mise à jour valide du profil."""
        user = User.objects.create_user(
            email="test@example.com",
            password="pass123",
            first_name="Old",
            last_name="Name",
        )

        form_data = {
            "first_name": "New",
            "last_name": "Name",
            "email": "test@example.com",
        }
        form = UserProfileForm(data=form_data, instance=user)

        assert form.is_valid()
        updated_user = form.save()

        assert updated_user.first_name == "New"

    def test_cannot_use_existing_email(self):
        """Test qu'on ne peut pas utiliser un email déjà pris."""
        User.objects.create_user(email="other@example.com", password="pass123")
        user = User.objects.create_user(email="test@example.com", password="pass123")

        form_data = {
            "first_name": "Test",
            "last_name": "User",
            "email": "other@example.com",
        }
        form = UserProfileForm(data=form_data, instance=user)

        assert not form.is_valid()
        assert "email" in form.errors
