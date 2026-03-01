"""Tests pour les vues events."""

import pytest
from datetime import timedelta
from django.utils import timezone
from django.urls import reverse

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
def user2(db):
    """Fixture pour créer un deuxième utilisateur de test."""
    return User.objects.create_user(
        email="test2@example.com",
        password="testpass123",
        first_name="Test2",
        last_name="User2",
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
def association2(db, category, user2):
    """Fixture pour créer une deuxième association de test."""
    return Association.objects.create(
        siret="98765432109876",
        name="Association Test 2",
        description="Description 2",
        category=category,
        address="2 rue de Test",
        email="asso2@test.com",
        phone="0987654321",
        status=Association.STATUS_ACTIVE,
        validated_by=user2,
    )


@pytest.fixture
def published_event(db, association, user):
    """Fixture pour créer un événement publié."""
    now = timezone.now()
    return Event.objects.create(
        association=association,
        created_by=user,
        title="Événement Publié",
        description="Description",
        start_date=now + timedelta(days=7),
        end_date=now + timedelta(days=7, hours=2),
        location="Salle des fêtes",
        is_free=True,
        max_participants=50,
        status=Event.STATUS_PUBLISHED,
    )


@pytest.fixture
def draft_event(db, association, user):
    """Fixture pour créer un événement en brouillon."""
    now = timezone.now()
    return Event.objects.create(
        association=association,
        created_by=user,
        title="Événement Brouillon",
        description="Description",
        start_date=now + timedelta(days=7),
        end_date=now + timedelta(days=7, hours=2),
        location="Salle des fêtes",
        is_free=True,
        max_participants=50,
        status=Event.STATUS_DRAFT,
    )


@pytest.mark.django_db
class TestEventListView:
    """Tests de la vue EventListView."""

    def test_list_shows_published_events(self, client, published_event):
        """Test que la liste affiche les événements publiés."""
        response = client.get(reverse("events:list"))
        assert response.status_code == 200
        assert published_event.title in response.content.decode()

    def test_list_hides_draft_events(self, client, draft_event):
        """Test que la liste cache les brouillons."""
        response = client.get(reverse("events:list"))
        assert response.status_code == 200
        assert draft_event.title not in response.content.decode()

    def test_list_shows_future_events_only(self, client, association, user):
        """Test que seuls les événements futurs sont affichés."""
        now = timezone.now()
        # Créer un événement passé
        past_event = Event.objects.create(
            association=association,
            created_by=user,
            title="Événement Passé",
            description="Description",
            start_date=now - timedelta(days=7),
            end_date=now - timedelta(days=7, hours=-2),
            location="Salle",
            is_free=True,
            max_participants=50,
            status=Event.STATUS_PUBLISHED,
        )

        response = client.get(reverse("events:list"))
        assert response.status_code == 200
        assert past_event.title not in response.content.decode()


@pytest.mark.django_db
class TestEventDetailView:
    """Tests de la vue EventDetailView."""

    def test_detail_shows_published_event(self, client, published_event):
        """Test que le détail affiche un événement publié."""
        response = client.get(
            reverse("events:detail", kwargs={"pk": published_event.pk})
        )
        assert response.status_code == 200
        assert published_event.title in response.content.decode()

    def test_detail_hides_draft_from_public(self, client, draft_event):
        """Test que le détail cache les brouillons au public."""
        response = client.get(reverse("events:detail", kwargs={"pk": draft_event.pk}))
        assert response.status_code == 404

    def test_detail_shows_draft_to_owner(self, client, user, draft_event):
        """Test que le propriétaire peut voir ses brouillons."""
        client.force_login(user)
        response = client.get(reverse("events:detail", kwargs={"pk": draft_event.pk}))
        assert response.status_code == 200
        assert draft_event.title in response.content.decode()

    def test_detail_shows_pricings(self, client, published_event):
        """Test que les tarifs sont affichés."""
        EventPricing.objects.create(
            event=published_event,
            name="Tarif adulte",
            price=15.00,
        )

        response = client.get(
            reverse("events:detail", kwargs={"pk": published_event.pk})
        )
        assert response.status_code == 200
        assert "Tarif adulte" in response.content.decode()


@pytest.mark.django_db
class TestMyEventsListView:
    """Tests de la vue MyEventsListView."""

    def test_requires_login(self, client):
        """Test que la vue nécessite une connexion."""
        response = client.get(reverse("events:my_list"))
        assert response.status_code == 302  # Redirection vers login

    def test_shows_user_events(self, client, user, published_event):
        """Test que l'utilisateur voit ses événements."""
        client.force_login(user)
        response = client.get(reverse("events:my_list"))
        assert response.status_code == 200
        assert published_event.title in response.content.decode()

    def test_hides_other_user_events(self, client, user2, published_event):
        """Test qu'un utilisateur ne voit pas les événements des autres."""
        client.force_login(user2)
        response = client.get(reverse("events:my_list"))
        assert response.status_code == 200
        assert published_event.title not in response.content.decode()


@pytest.mark.django_db
class TestEventCreateView:
    """Tests de la vue EventCreateView."""

    def test_requires_login(self, client, association):
        """Test que la création nécessite une connexion."""
        response = client.get(
            reverse("events:create", kwargs={"association_pk": association.pk})
        )
        assert response.status_code == 302

    def test_requires_ownership(self, client, user2, association):
        """Test que seul le propriétaire peut créer un événement."""
        client.force_login(user2)
        response = client.get(
            reverse("events:create", kwargs={"association_pk": association.pk})
        )
        assert response.status_code == 404  # Association non trouvée pour cet user

    def test_owner_can_create(self, client, user, association):
        """Test que le propriétaire peut créer un événement."""
        client.force_login(user)
        response = client.get(
            reverse("events:create", kwargs={"association_pk": association.pk})
        )
        assert response.status_code == 200

    def test_create_event(self, client, user, association):
        """Test la création d'un événement."""
        client.force_login(user)
        now = timezone.now()

        data = {
            "title": "Nouvel Événement",
            "description": "Description",
            "start_date": (now + timedelta(days=7)).strftime("%Y-%m-%dT%H:%M"),
            "end_date": (now + timedelta(days=7, hours=2)).strftime("%Y-%m-%dT%H:%M"),
            "location": "Salle",
            "is_online": False,
            "online_url": "",
            "is_free": True,
            "max_participants": 50,
            # Formset vide
            "pricings-TOTAL_FORMS": "0",
            "pricings-INITIAL_FORMS": "0",
            "pricings-MIN_NUM_FORMS": "0",
            "pricings-MAX_NUM_FORMS": "1000",
        }

        response = client.post(
            reverse("events:create", kwargs={"association_pk": association.pk}),
            data,
        )
        assert response.status_code == 302  # Redirection après succès

        # Vérifier que l'événement a été créé
        event = Event.objects.get(title="Nouvel Événement")
        assert event.status == Event.STATUS_DRAFT
        assert event.association == association


@pytest.mark.django_db
class TestEventUpdateView:
    """Tests de la vue EventUpdateView."""

    def test_requires_login(self, client, published_event):
        """Test que la modification nécessite une connexion."""
        response = client.get(
            reverse("events:update", kwargs={"pk": published_event.pk})
        )
        assert response.status_code == 302

    def test_requires_ownership(self, client, user2, published_event):
        """Test que seul le propriétaire peut modifier."""
        client.force_login(user2)
        response = client.get(
            reverse("events:update", kwargs={"pk": published_event.pk})
        )
        assert response.status_code == 302  # Redirection avec message d'erreur

    def test_owner_can_update(self, client, user, published_event):
        """Test que le propriétaire peut modifier."""
        client.force_login(user)
        response = client.get(
            reverse("events:update", kwargs={"pk": published_event.pk})
        )
        assert response.status_code == 200

    def test_update_event(self, client, user, published_event):
        """Test la modification d'un événement."""
        client.force_login(user)
        now = timezone.now()

        data = {
            "title": "Titre Modifié",
            "description": published_event.description,
            "start_date": published_event.start_date.strftime("%Y-%m-%dT%H:%M"),
            "end_date": published_event.end_date.strftime("%Y-%m-%dT%H:%M"),
            "location": published_event.location,
            "is_online": False,
            "online_url": "",
            "is_free": True,
            "max_participants": published_event.max_participants,
            "status": Event.STATUS_PUBLISHED,
            # Formset vide
            "pricings-TOTAL_FORMS": "0",
            "pricings-INITIAL_FORMS": "0",
            "pricings-MIN_NUM_FORMS": "0",
            "pricings-MAX_NUM_FORMS": "1000",
        }

        response = client.post(
            reverse("events:update", kwargs={"pk": published_event.pk}),
            data,
        )
        assert response.status_code == 302

        # Vérifier la modification
        published_event.refresh_from_db()
        assert published_event.title == "Titre Modifié"

    def test_can_change_to_draft(self, client, user, published_event):
        """Test qu'on peut repasser en brouillon."""
        client.force_login(user)
        now = timezone.now()

        data = {
            "title": published_event.title,
            "description": published_event.description,
            "start_date": published_event.start_date.strftime("%Y-%m-%dT%H:%M"),
            "end_date": published_event.end_date.strftime("%Y-%m-%dT%H:%M"),
            "location": published_event.location,
            "is_online": False,
            "online_url": "",
            "is_free": True,
            "max_participants": published_event.max_participants,
            "status": Event.STATUS_DRAFT,
            # Formset vide
            "pricings-TOTAL_FORMS": "0",
            "pricings-INITIAL_FORMS": "0",
            "pricings-MIN_NUM_FORMS": "0",
            "pricings-MAX_NUM_FORMS": "1000",
        }

        response = client.post(
            reverse("events:update", kwargs={"pk": published_event.pk}),
            data,
        )
        assert response.status_code == 302

        published_event.refresh_from_db()
        assert published_event.status == Event.STATUS_DRAFT
