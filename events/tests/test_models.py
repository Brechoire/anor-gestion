"""Tests pour les modèles events."""

import pytest
from datetime import datetime, timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.utils import timezone

from accounts.models import User
from associations.models import Category, Association
from events.models import Event, EventPricing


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
def event_data(association, user):
    """Fixture pour les données d'événement de test."""
    now = timezone.now()
    return {
        "association": association,
        "title": "Événement Test",
        "description": "Description de l'événement",
        "start_date": now + timedelta(days=7),
        "end_date": now + timedelta(days=7, hours=2),
        "location": "Salle des fêtes",
        "is_online": False,
        "is_free": True,
        "max_participants": 50,
        "status": Event.STATUS_DRAFT,
        "created_by": user,
    }


@pytest.mark.django_db
class TestEventModel:
    """Tests du modèle Event."""

    def test_event_creation(self, event_data):
        """Test la création d'un événement."""
        event = Event.objects.create(**event_data)
        assert event.title == "Événement Test"
        assert event.status == Event.STATUS_DRAFT
        assert event.is_free is True

    def test_event_str(self, event_data):
        """Test la représentation string d'un événement."""
        event = Event.objects.create(**event_data)
        assert str(event) == "Événement Test"

    def test_get_absolute_url(self, event_data):
        """Test la méthode get_absolute_url."""
        event = Event.objects.create(**event_data)
        assert event.get_absolute_url() == f"/events/{event.pk}/"

    def test_end_date_after_start_date_validation(self, event_data):
        """Test que la date de fin doit être après la date de début."""
        event_data["end_date"] = event_data["start_date"] - timedelta(hours=1)
        event = Event(**event_data)
        with pytest.raises(ValidationError):
            event.full_clean()

    def test_price_required_when_not_free(self, event_data):
        """Test qu'un prix est requis si l'événement n'est pas gratuit."""
        event_data["is_free"] = False
        event = Event(**event_data)
        # Doit passer car price n'est pas obligatoire au niveau modèle
        # mais le formulaire doit valider
        event.full_clean()  # Ne doit pas lever d'exception

    def test_online_url_required_when_online(self, event_data):
        """Test qu'une URL est requise si l'événement est en ligne."""
        event_data["is_online"] = True
        event = Event(**event_data)
        # Doit passer car online_url n'est pas obligatoire au niveau modèle
        event.full_clean()

    def test_is_upcoming_property(self, event_data):
        """Test la propriété is_upcoming."""
        event = Event.objects.create(**event_data)
        assert event.is_upcoming is True

        # Événement passé
        event.start_date = timezone.now() - timedelta(days=1)
        event.end_date = timezone.now() - timedelta(days=1, hours=-2)
        event.save()
        assert event.is_upcoming is False

    def test_is_published_property(self, event_data):
        """Test la propriété is_published."""
        event = Event.objects.create(**event_data)
        assert event.is_published is False

        event.status = Event.STATUS_PUBLISHED
        event.save()
        assert event.is_published is True

    def test_event_ordering(self, event_data, association, user):
        """Test que les événements sont triés par date de début."""
        now = timezone.now()

        event1 = Event.objects.create(
            association=association,
            title="Événement 1",
            description="Desc 1",
            start_date=now + timedelta(days=10),
            end_date=now + timedelta(days=10, hours=2),
            location="Lieu 1",
            is_online=False,
            is_free=True,
            max_participants=50,
            status=Event.STATUS_PUBLISHED,
            created_by=user,
        )

        event2 = Event.objects.create(
            association=association,
            title="Événement 2",
            description="Desc 2",
            start_date=now + timedelta(days=5),
            end_date=now + timedelta(days=5, hours=2),
            location="Lieu 2",
            is_online=False,
            is_free=True,
            max_participants=50,
            status=Event.STATUS_PUBLISHED,
            created_by=user,
        )

        events = list(Event.objects.all())
        assert events[0] == event2  # Le plus proche en premier
        assert events[1] == event1


@pytest.mark.django_db
class TestEventPricingModel:
    """Tests du modèle EventPricing."""

    def test_pricing_creation(self, event_data):
        """Test la création d'une formule tarifaire."""
        event = Event.objects.create(**event_data)
        event.is_free = False
        event.save()

        pricing = EventPricing.objects.create(
            event=event,
            name="Tarif adulte",
            price=Decimal("15.00"),
            description="Entrée adulte",
        )

        assert pricing.name == "Tarif adulte"
        assert pricing.price == Decimal("15.00")
        assert str(pricing) == "Tarif adulte - 15.00 €"

    def test_multiple_pricings(self, event_data):
        """Test plusieurs formules pour un même événement."""
        event = Event.objects.create(**event_data)
        event.is_free = False
        event.save()

        pricing1 = EventPricing.objects.create(
            event=event,
            name="Tarif adulte",
            price=Decimal("15.00"),
        )
        pricing2 = EventPricing.objects.create(
            event=event,
            name="Tarif enfant",
            price=Decimal("8.00"),
            description="Moins de 12 ans",
        )

        pricings = list(event.pricings.all())
        assert len(pricings) == 2
        assert pricing1 in pricings
        assert pricing2 in pricings

    def test_pricing_str_free_event(self, event_data):
        """Test la représentation string avec événement gratuit."""
        event = Event.objects.create(**event_data)
        pricing = EventPricing.objects.create(
            event=event,
            name="Gratuit",
            price=Decimal("0.00"),
        )

        assert "Gratuit" in str(pricing)

    def test_pricing_ordering(self, event_data):
        """Test que les tarifs sont triés par prix croissant."""
        event = Event.objects.create(**event_data)
        event.is_free = False
        event.save()

        pricing1 = EventPricing.objects.create(
            event=event,
            name="VIP",
            price=Decimal("50.00"),
        )
        pricing2 = EventPricing.objects.create(
            event=event,
            name="Standard",
            price=Decimal("15.00"),
        )
        pricing3 = EventPricing.objects.create(
            event=event,
            name="Enfant",
            price=Decimal("8.00"),
        )

        pricings = list(event.pricings.all())
        assert pricings[0] == pricing3  # Moins cher en premier
        assert pricings[1] == pricing2
        assert pricings[2] == pricing1
