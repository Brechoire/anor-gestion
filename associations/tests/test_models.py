import pytest
from django.core.exceptions import ValidationError
from accounts.models import User
from associations.models import (
    Category,
    Association,
    AssociationMembership,
    AssociationHistory,
    TransferRequest,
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
def association(db, category):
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
    )


@pytest.fixture
def pending_association(db, category):
    """Fixture pour créer une association en attente de test."""
    return Association.objects.create(
        siret="98765432109876",
        name="Association Pending",
        description="Description pending",
        category=category,
        address="2 rue de Test",
        email="pending@test.com",
        phone="0987654321",
        status=Association.STATUS_PENDING,
    )


@pytest.fixture
def president_membership(db, user, association):
    """Fixture pour créer un membership président."""
    return AssociationMembership.objects.create(
        user=user, association=association, role=AssociationMembership.ROLE_PRESIDENT
    )


@pytest.mark.django_db
class TestCategoryModel:
    """Tests du modèle Category."""

    def test_category_creation(self, category):
        """Test la création d'une catégorie."""
        assert category.name == "Sport"
        assert category.order == 1

    def test_category_str(self, category):
        """Test la représentation string d'une catégorie."""
        assert str(category) == "Sport"


@pytest.mark.django_db
class TestAssociationModel:
    """Tests du modèle Association."""

    def test_association_creation(self, association):
        """Test la création d'une association."""
        assert association.siret == "12345678901234"
        assert association.name == "Association Test"
        assert association.status == Association.STATUS_ACTIVE

    def test_association_str(self, association):
        """Test la représentation string d'une association."""
        assert str(association) == "Association Test"

    def test_siret_validator(self, category):
        """Test que le SIRET doit avoir exactement 14 chiffres."""
        # SIRET invalide (trop court)
        with pytest.raises(ValidationError):
            assoc = Association(
                siret="12345",
                name="Test",
                description="Test",
                category=category,
                address="Test",
                email="test@test.com",
                phone="0123456789",
            )
            assoc.full_clean()

    def test_siret_unique(self, association, category):
        """Test que le SIRET doit être unique."""
        with pytest.raises(Exception):  # IntegrityError
            Association.objects.create(
                siret="12345678901234",  # Même SIRET
                name="Autre Association",
                description="Test",
                category=category,
                address="Test",
                email="autre@test.com",
                phone="0123456789",
            )

    def test_get_absolute_url(self, association):
        """Test la méthode get_absolute_url."""
        assert association.get_absolute_url() == f"/associations/{association.pk}/"

    def test_is_active_property(self, association, pending_association):
        """Test la propriété is_active."""
        assert association.is_active is True
        assert pending_association.is_active is False

    def test_is_pending_property(self, association, pending_association):
        """Test la propriété is_pending."""
        assert association.is_pending is False
        assert pending_association.is_pending is True

    def test_get_president(self, association, user, president_membership):
        """Test la récupération du président."""
        president = association.get_president()
        assert president == user

    def test_get_president_no_president(self, association):
        """Test get_president sans président."""
        assert association.get_president() is None

    def test_validate(self, pending_association, user):
        """Test la validation d'une association."""
        assert pending_association.status == Association.STATUS_PENDING
        pending_association.validate(user)
        assert pending_association.status == Association.STATUS_ACTIVE
        assert pending_association.validated_by == user
        assert pending_association.validated_at is not None


@pytest.mark.django_db
class TestAssociationMembershipModel:
    """Tests du modèle AssociationMembership."""

    def test_membership_creation(self, user, association):
        """Test la création d'un membership."""
        membership = AssociationMembership.objects.create(
            user=user, association=association, role=AssociationMembership.ROLE_MEMBRE
        )
        assert membership.user == user
        assert membership.association == association
        assert membership.role == AssociationMembership.ROLE_MEMBRE

    def test_membership_str(self, user, association):
        """Test la représentation string d'un membership."""
        membership = AssociationMembership.objects.create(
            user=user,
            association=association,
            role=AssociationMembership.ROLE_PRESIDENT,
        )
        expected = f"{user} - {association} (Président)"
        assert str(membership) == expected

    def test_is_president_property(self, user, association):
        """Test la propriété is_president."""
        membership_president = AssociationMembership.objects.create(
            user=user,
            association=association,
            role=AssociationMembership.ROLE_PRESIDENT,
        )
        assert membership_president.is_president is True

        user2 = User.objects.create_user(
            email="member@test.com", password="testpass123"
        )
        membership_member = AssociationMembership.objects.create(
            user=user2, association=association, role=AssociationMembership.ROLE_MEMBRE
        )
        assert membership_member.is_president is False

    def test_can_manage_property(self, user, association):
        """Test la propriété can_manage."""
        membership_president = AssociationMembership.objects.create(
            user=user,
            association=association,
            role=AssociationMembership.ROLE_PRESIDENT,
        )
        assert membership_president.can_manage is True

        user2 = User.objects.create_user(
            email="member@test.com", password="testpass123"
        )
        membership_member = AssociationMembership.objects.create(
            user=user2, association=association, role=AssociationMembership.ROLE_MEMBRE
        )
        assert membership_member.can_manage is False

    def test_unique_membership(self, user, association):
        """Test qu'un utilisateur ne peut avoir qu'un membership par association."""
        AssociationMembership.objects.create(
            user=user,
            association=association,
            role=AssociationMembership.ROLE_PRESIDENT,
        )
        with pytest.raises(Exception):  # IntegrityError
            AssociationMembership.objects.create(
                user=user,
                association=association,
                role=AssociationMembership.ROLE_MEMBRE,
            )


@pytest.mark.django_db
class TestAssociationHistoryModel:
    """Tests du modèle AssociationHistory."""

    def test_history_creation(self, association, user):
        """Test la création d'un historique."""
        history = AssociationHistory.objects.create(
            association=association,
            event_type=AssociationHistory.EVENT_CREATED,
            description="Test event",
            performed_by=user,
        )
        assert history.association == association
        assert history.event_type == AssociationHistory.EVENT_CREATED


@pytest.mark.django_db
class TestTransferRequestModel:
    """Tests du modèle TransferRequest."""

    def test_transfer_creation(self, association, user, user2):
        """Test la création d'une demande de transfert."""
        transfer = TransferRequest.objects.create(
            association=association,
            from_user=user,
            to_user=user2,
            message="Test transfer",
        )
        assert transfer.status == TransferRequest.STATUS_PENDING

    def test_transfer_accept(self, association, user, user2):
        """Test l'acceptation d'un transfert."""
        # Créer le membership président
        AssociationMembership.objects.create(
            user=user,
            association=association,
            role=AssociationMembership.ROLE_PRESIDENT,
        )
        # Créer le membership du destinataire
        AssociationMembership.objects.create(
            user=user2, association=association, role=AssociationMembership.ROLE_MEMBRE
        )

        transfer = TransferRequest.objects.create(
            association=association, from_user=user, to_user=user2
        )

        transfer.accept()

        # Vérifier que le transfert est accepté
        assert transfer.status == TransferRequest.STATUS_ACCEPTED

        # Vérifier que les rôles ont été mis à jour
        old_president_membership = AssociationMembership.objects.get(
            user=user, association=association
        )
        assert old_president_membership.role == AssociationMembership.ROLE_MEMBRE

        new_president_membership = AssociationMembership.objects.get(
            user=user2, association=association
        )
        assert new_president_membership.role == AssociationMembership.ROLE_PRESIDENT

        # Vérifier que l'historique a été créé
        history = AssociationHistory.objects.filter(
            association=association,
            event_type=AssociationHistory.EVENT_PRESIDENT_CHANGED,
        ).first()
        assert history is not None

    def test_transfer_reject(self, association, user, user2):
        """Test le refus d'un transfert."""
        transfer = TransferRequest.objects.create(
            association=association, from_user=user, to_user=user2
        )

        transfer.reject()

        assert transfer.status == TransferRequest.STATUS_REJECTED
        assert transfer.responded_at is not None
