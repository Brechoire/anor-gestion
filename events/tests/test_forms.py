"""Tests pour les formulaires events."""

import pytest
from datetime import timedelta
from decimal import Decimal
from django.utils import timezone

from accounts.models import User
from associations.models import Category, Association
from events.models import Event, EventPricing
from events.forms import (
    EventCreateForm,
    EventUpdateForm,
    EventPricingForm,
    EventPricingFormSet,
)


@pytest.fixture
def user(db):
    """Fixture pour créer un utilisateur de test."""
    return User.objects.create_user(
        email="test@example.com",
        password="testpass123",
        first_name="Test",
        last_name="User",
    )


@pytest.fixture
def category(db):
    """Fixture pour créer une catégorie de test."""
    return Category.objects.create(name="Sport", order=1)


@pytest.fixture
def association(db, category, user):
    """Fixture pour créer une association de test."""
    return Association.objects.create(
        siret="12345678901234",
        name="Association Test",
        description="Description de test",
        category=category,
        address="1 rue de Test",
        email="asso@test.com",
        phone="0123456789",
        status=Association.STATUS_ACTIVE,
        validated_by=user,
    )


@pytest.fixture
def valid_event_data():
    """Fixture pour les données valides d'un événement."""
    now = timezone.now()
    return {
        "title": "Événement Test",
        "description": "Description de l'événement",
        "start_date": (now + timedelta(days=7)).strftime("%Y-%m-%dT%H:%M"),
        "end_date": (now + timedelta(days=7, hours=2)).strftime("%Y-%m-%dT%H:%M"),
        "location": "Salle des fêtes",
        "is_online": False,
        "online_url": "",
        "is_free": True,
        "max_participants": 50,
    }


@pytest.mark.django_db
class TestEventCreateForm:
    """Tests du formulaire EventCreateForm."""

    def test_valid_form(self, user, association, valid_event_data):
        """Test un formulaire valide."""
        form = EventCreateForm(
            data=valid_event_data,
            user=user,
            association=association,
        )
        assert form.is_valid()

    def test_missing_required_fields(self, user, association):
        """Test que les champs requis sont bien requis."""
        form = EventCreateForm(
            data={},
            user=user,
            association=association,
        )
        assert not form.is_valid()
        assert "title" in form.errors
        assert "description" in form.errors
        assert "start_date" in form.errors
        assert "end_date" in form.errors
        assert "location" in form.errors

    def test_end_date_before_start_date(self, user, association, valid_event_data):
        """Test que la date de fin doit être après la date de début."""
        now = timezone.now()
        valid_event_data["start_date"] = (now + timedelta(days=7)).strftime(
            "%Y-%m-%dT%H:%M"
        )
        valid_event_data["end_date"] = (now + timedelta(days=6)).strftime(
            "%Y-%m-%dT%H:%M"
        )

        form = EventCreateForm(
            data=valid_event_data,
            user=user,
            association=association,
        )
        assert not form.is_valid()
        assert "__all__" in form.errors

    def test_past_start_date(self, user, association, valid_event_data):
        """Test que la date de début ne peut pas être dans le passé."""
        now = timezone.now()
        valid_event_data["start_date"] = (now - timedelta(days=1)).strftime(
            "%Y-%m-%dT%H:%M"
        )
        valid_event_data["end_date"] = (now + timedelta(days=1)).strftime(
            "%Y-%m-%dT%H:%M"
        )

        form = EventCreateForm(
            data=valid_event_data,
            user=user,
            association=association,
        )
        assert not form.is_valid()
        assert "__all__" in form.errors

    def test_online_event_requires_url(self, user, association, valid_event_data):
        """Test qu'un événement en ligne nécessite une URL."""
        valid_event_data["is_online"] = True
        valid_event_data["online_url"] = ""

        form = EventCreateForm(
            data=valid_event_data,
            user=user,
            association=association,
        )
        assert not form.is_valid()
        assert "online_url" in form.errors

    def test_online_event_with_valid_url(self, user, association, valid_event_data):
        """Test qu'un événement en ligne avec URL valide passe."""
        valid_event_data["is_online"] = True
        valid_event_data["online_url"] = "https://meet.example.com/event"

        form = EventCreateForm(
            data=valid_event_data,
            user=user,
            association=association,
        )
        assert form.is_valid()

    def test_form_save_creates_draft(self, user, association, valid_event_data):
        """Test que le formulaire crée un événement en brouillon."""
        form = EventCreateForm(
            data=valid_event_data,
            user=user,
            association=association,
        )
        assert form.is_valid()

        event = form.save()
        assert event.status == Event.STATUS_DRAFT
        assert event.association == association
        assert event.created_by == user


@pytest.mark.django_db
class TestEventUpdateForm:
    """Tests du formulaire EventUpdateForm."""

    def test_update_title(self, user, association, valid_event_data):
        """Test la mise à jour du titre."""
        # Créer un événement d'abord
        event = Event.objects.create(
            association=association,
            created_by=user,
            title="Ancien titre",
            description="Description",
            start_date=timezone.now() + timedelta(days=7),
            end_date=timezone.now() + timedelta(days=7, hours=2),
            location="Lieu",
            is_free=True,
            max_participants=50,
            status=Event.STATUS_DRAFT,
        )

        # Mettre à jour
        valid_event_data["title"] = "Nouveau titre"
        valid_event_data["status"] = Event.STATUS_PUBLISHED

        form = EventUpdateForm(data=valid_event_data, instance=event)
        assert form.is_valid()

        updated_event = form.save()
        assert updated_event.title == "Nouveau titre"
        assert updated_event.status == Event.STATUS_PUBLISHED

    def test_can_change_to_draft(self, user, association, valid_event_data):
        """Test qu'on peut repasser en brouillon."""
        event = Event.objects.create(
            association=association,
            created_by=user,
            title="Titre",
            description="Description",
            start_date=timezone.now() + timedelta(days=7),
            end_date=timezone.now() + timedelta(days=7, hours=2),
            location="Lieu",
            is_free=True,
            max_participants=50,
            status=Event.STATUS_PUBLISHED,
        )

        valid_event_data["status"] = Event.STATUS_DRAFT
        form = EventUpdateForm(data=valid_event_data, instance=event)
        assert form.is_valid()

        updated_event = form.save()
        assert updated_event.status == Event.STATUS_DRAFT


@pytest.mark.django_db
class TestEventPricingForm:
    """Tests du formulaire EventPricingForm."""

    def test_valid_pricing(self):
        """Test une formule tarifaire valide."""
        form = EventPricingForm(
            data={
                "name": "Tarif adulte",
                "price": "15.00",
                "description": "Entrée adulte",
            }
        )
        assert form.is_valid()

    def test_negative_price(self):
        """Test qu'un prix négatif est rejeté."""
        form = EventPricingForm(
            data={
                "name": "Tarif adulte",
                "price": "-10.00",
            }
        )
        assert not form.is_valid()
        assert "price" in form.errors

    def test_free_pricing(self):
        """Test une formule gratuite."""
        form = EventPricingForm(
            data={
                "name": "Gratuit",
                "price": "0.00",
            }
        )
        assert form.is_valid()

    def test_missing_name(self):
        """Test que le nom est requis."""
        form = EventPricingForm(
            data={
                "price": "15.00",
            }
        )
        assert not form.is_valid()
        assert "name" in form.errors


@pytest.mark.django_db
class TestEventPricingFormSet:
    """Tests du formset EventPricingFormSet."""

    def test_create_pricings_with_event(self, user, association):
        """Test la création de plusieurs tarifs avec un événement."""
        event = Event.objects.create(
            association=association,
            created_by=user,
            title="Événement payant",
            description="Description",
            start_date=timezone.now() + timedelta(days=7),
            end_date=timezone.now() + timedelta(days=7, hours=2),
            location="Lieu",
            is_free=False,
            max_participants=50,
            status=Event.STATUS_DRAFT,
        )

        formset_data = {
            "pricings-TOTAL_FORMS": "2",
            "pricings-INITIAL_FORMS": "0",
            "pricings-MIN_NUM_FORMS": "0",
            "pricings-MAX_NUM_FORMS": "1000",
            "pricings-0-name": "Tarif adulte",
            "pricings-0-price": "15.00",
            "pricings-0-description": "",
            "pricings-0-DELETE": "",
            "pricings-1-name": "Tarif enfant",
            "pricings-1-price": "8.00",
            "pricings-1-description": "Moins de 12 ans",
            "pricings-1-DELETE": "",
        }

        formset = EventPricingFormSet(data=formset_data, instance=event)
        assert formset.is_valid()

        # Sauvegarder
        formset.save()

        # Vérifier que les tarifs ont été créés
        pricings = event.pricings.all()
        assert pricings.count() == 2
        assert pricings.filter(name="Tarif adulte", price=Decimal("15.00")).exists()
        assert pricings.filter(name="Tarif enfant", price=Decimal("8.00")).exists()

    def test_delete_pricing(self, user, association):
        """Test la suppression d'un tarif."""
        event = Event.objects.create(
            association=association,
            created_by=user,
            title="Événement",
            description="Description",
            start_date=timezone.now() + timedelta(days=7),
            end_date=timezone.now() + timedelta(days=7, hours=2),
            location="Lieu",
            is_free=False,
            max_participants=50,
            status=Event.STATUS_DRAFT,
        )

        # Créer un tarif
        pricing = EventPricing.objects.create(
            event=event, name="À supprimer", price=Decimal("20.00")
        )

        formset_data = {
            "pricings-TOTAL_FORMS": "1",
            "pricings-INITIAL_FORMS": "1",
            "pricings-MIN_NUM_FORMS": "0",
            "pricings-MAX_NUM_FORMS": "1000",
            "pricings-0-id": str(pricing.id),
            "pricings-0-name": "À supprimer",
            "pricings-0-price": "20.00",
            "pricings-0-DELETE": "on",
        }

        formset = EventPricingFormSet(data=formset_data, instance=event)
        assert formset.is_valid()
        formset.save()

        assert event.pricings.count() == 0
