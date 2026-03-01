"""
Tests pour le modèle User personnalisé.
Approche TDD : tests écrits avant l'implémentation.
"""
import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError


User = get_user_model()


@pytest.mark.django_db
class TestUserModel:
    """Tests du modèle User avec email comme identifiant."""
    
    def test_create_user_with_email_success(self):
        """Test la création d'un utilisateur avec email."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='John',
            last_name='Doe'
        )
        
        assert user.email == 'test@example.com'
        assert user.first_name == 'John'
        assert user.last_name == 'Doe'
        assert user.check_password('testpass123')
        assert user.is_active is True
        assert user.is_staff is False
        assert user.is_superuser is False
    
    def test_create_user_without_email_raises_error(self):
        """Test que la création sans email lève une erreur."""
        with pytest.raises(ValueError, match='L\'email est obligatoire'):
            User.objects.create_user(email='', password='testpass123')
    
    def test_create_superuser_success(self):
        """Test la création d'un superutilisateur."""
        admin_user = User.objects.create_superuser(
            email='admin@example.com',
            password='adminpass123'
        )
        
        assert admin_user.email == 'admin@example.com'
        assert admin_user.is_active is True
        assert admin_user.is_staff is True
        assert admin_user.is_superuser is True
    
    def test_email_normalized(self):
        """Test que l'email est normalisé en minuscules."""
        user = User.objects.create_user(
            email='TEST@EXAMPLE.COM',
            password='testpass123'
        )
        
        assert user.email == 'test@example.com'
    
    def test_user_str_method(self):
        """Test la représentation string de l'utilisateur."""
        user = User.objects.create_user(
            email='test@example.com',
            first_name='John',
            last_name='Doe'
        )
        
        assert str(user) == 'test@example.com'
    
    def test_get_full_name(self):
        """Test la méthode get_full_name."""
        user = User.objects.create_user(
            email='test@example.com',
            first_name='John',
            last_name='Doe'
        )
        
        assert user.get_full_name() == 'John Doe'
    
    def test_get_full_name_without_names(self):
        """Test get_full_name sans prénom/nom."""
        user = User.objects.create_user(email='test@example.com')
        
        assert user.get_full_name() == ''
    
    def test_get_short_name(self):
        """Test la méthode get_short_name."""
        user = User.objects.create_user(
            email='test@example.com',
            first_name='John'
        )
        
        assert user.get_short_name() == 'John'
    
    def test_email_unique_constraint(self):
        """Test que l'email doit être unique."""
        User.objects.create_user(email='test@example.com', password='pass123')
        
        with pytest.raises(Exception):  # IntegrityError
            User.objects.create_user(email='test@example.com', password='pass456')
    
    def test_user_has_required_fields(self):
        """Test que les champs requis sont présents."""
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='John',
            last_name='Doe'
        )
        
        assert hasattr(user, 'email')
        assert hasattr(user, 'first_name')
        assert hasattr(user, 'last_name')
        assert hasattr(user, 'is_active')
        assert hasattr(user, 'is_staff')
        assert hasattr(user, 'date_joined')
        assert hasattr(user, 'last_login')
