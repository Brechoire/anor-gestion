"""
Commande Django pour générer des données fictives (utilisateurs et associations).

Usage:
    python manage.py generate_fake_data
    python manage.py generate_fake_data --reset
    python manage.py generate_fake_data --users=100 --associations=30
"""

import random
from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model
from associations.models import Category, Association, AssociationMembership

User = get_user_model()


class Command(BaseCommand):
    help = "Génère des données fictives : utilisateurs et associations"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Efface toutes les données existantes avant de générer",
        )
        parser.add_argument(
            "--users",
            type=int,
            default=60,
            help="Nombre d'utilisateurs à créer (défaut: 60)",
        )
        parser.add_argument(
            "--associations",
            type=int,
            default=20,
            help="Nombre d'associations à créer (défaut: 20)",
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS(">>> Démarrage de la génération de données fictives...")
        )

        if options["reset"]:
            self.reset_data()

        # Données de test
        self.first_names = [
            "Jean",
            "Marie",
            "Pierre",
            "Sophie",
            "Michel",
            "Isabelle",
            "André",
            "Catherine",
            "Philippe",
            "Nathalie",
            "Louis",
            "Christine",
            "Alain",
            "Françoise",
            "Nicolas",
            "Valérie",
            "Bernard",
            "Véronique",
            "René",
            "Stéphanie",
            "Robert",
            "Sandrine",
            "Daniel",
            "Chantal",
            "Roger",
            "Patricia",
            "Paul",
            "Aurélie",
            "Jacques",
            "Julie",
            "Henri",
            "Céline",
            "Georges",
            "Émilie",
            "François",
            "Karine",
            "Patrick",
            "Laurence",
            "Joseph",
            "Hélène",
            "David",
            "Bénédicte",
            "Thomas",
            "Caroline",
            "Olivier",
            "Florence",
            "Sébastien",
            "Marion",
            "Éric",
            "Sylvie",
            "Alexandre",
            "Aurélie",
            "Maxime",
            "Jessica",
            "Antoine",
            "Mélanie",
            "Kévin",
            "Justine",
            "Benoît",
            "Camille",
        ]

        self.last_names = [
            "Martin",
            "Bernard",
            "Dubois",
            "Thomas",
            "Robert",
            "Richard",
            "Petit",
            "Durand",
            "Leroy",
            "Moreau",
            "Simon",
            "Laurent",
            "Lefebvre",
            "Michel",
            "Garcia",
            "David",
            "Bertrand",
            "Roux",
            "Vincent",
            "Fournier",
            "Morel",
            "Girard",
            "André",
            "Lefranc",
            "Mercier",
            "Dupont",
            "Lambert",
            "Bonnet",
            "François",
            "Martinez",
            "Legrand",
            "Garnier",
            "Faure",
            "Rousseau",
            "Nguyen",
            "Guerin",
            "Muller",
            "Guillaume",
            "Clement",
            "Morin",
            "Maillard",
            "Marchal",
            "Boyer",
            "Gauthier",
            "Roger",
            "Pereira",
            "Lucas",
            "Goncalves",
            "Lemoine",
            "Vidal",
            "Fernandez",
            "Perez",
            "Leclerc",
            "Gautier",
            "Barbier",
            "Brunet",
            "Brun",
            "Roy",
            "Picard",
            "Rolland",
        ]

        self.association_prefixes = [
            "Les Amis du",
            "Association",
            "Club",
            "Comité",
            "Union",
            "Fédération",
            "Groupement",
            "Collectif",
            "Rassemblement",
            "Alliance",
        ]

        self.association_names = [
            "Parc Municipal",
            "Centre Culturel",
            "Quartier Saint-Michel",
            "Sportif Local",
            "Anciens Combattants",
            "Parents d'Élèves",
            "Jeunes Entrepreneurs",
            "Art et Culture",
            "Environnement Durable",
            "Solidarité Active",
            "Aide aux Personnes Âgées",
            "Promotion du Sport",
            "Défense du Patrimoine",
            "Soutien Scolaire",
            "Handicap et Inclusion",
            "Actions Humanitaires",
            "Musique et Arts",
            "Théâtre Amateur",
            "Photographie",
            "Cinéma et Audiovisuel",
            "Danse Contemporaine",
            "Chorale Municipale",
            "Jardin Partagé",
            "Cyclisme Urbain",
            "Randonnée Pédestre",
            "Plongée Sous-Marine",
            "Tennis de Table",
            "Basketball Local",
            "Football Amateur",
            "Volleyball Mixte",
            "Yoga et Bien-être",
            "Méditation et Zen",
            "Cuisine du Monde",
            "Gastronomie Locale",
            "Vins et Terroirs",
            "Histoire Locale",
            "Mémoire et Patrimoine",
            "Innovation Numérique",
            "Robotique Éducative",
            "Coder pour Tous",
        ]

        self.cities = [
            "Lyon",
            "Marseille",
            "Toulouse",
            "Nice",
            "Nantes",
            "Strasbourg",
            "Montpellier",
            "Bordeaux",
            "Lille",
            "Rennes",
            "Reims",
            "Saint-Étienne",
            "Le Havre",
            "Toulon",
            "Grenoble",
            "Dijon",
            "Angers",
            "Nîmes",
            "Villeurbanne",
            "Clermont-Ferrand",
            "Saint-Denis",
            "La Rochelle",
            "Le Mans",
        ]

        self.streets = [
            "Rue de la République",
            "Avenue des Champs-Élysées",
            "Boulevard Saint-Germain",
            "Rue du Commerce",
            "Place de la Mairie",
            "Rue de Paris",
            "Avenue Jean Jaurès",
            "Boulevard de la Liberté",
            "Rue Victor Hugo",
            "Avenue de la Gare",
            "Rue Nationale",
            "Place du Marché",
            "Rue des Écoles",
            "Avenue des Sports",
            "Rue Saint-Michel",
            "Boulevard Gambetta",
            "Rue de la Fontaine",
            "Place Centrale",
        ]

        # Créer les catégories
        self.create_categories()

        # Créer les utilisateurs
        users = self.create_users(options["users"])

        # Créer les associations
        associations = self.create_associations(options["associations"], users)

        # Créer les memberships
        self.create_memberships(associations, users)

        self.stdout.write(self.style.SUCCESS(f"\n[OK] Génération terminée !"))
        self.stdout.write(
            self.style.SUCCESS(f"   • {options['users']} utilisateurs créés")
        )
        self.stdout.write(
            self.style.SUCCESS(f"   • {options['associations']} associations créées")
        )
        self.stdout.write(
            self.style.WARNING(
                f"\n[INFO] Mot de passe par défaut pour tous les utilisateurs : demo12345"
            )
        )

    def reset_data(self):
        """Efface toutes les données existantes."""
        self.stdout.write(
            self.style.WARNING("XXX  Suppression des données existantes...")
        )

        # Supprimer dans l'ordre pour respecter les contraintes FK
        AssociationMembership.objects.all().delete()
        Association.objects.all().delete()
        Category.objects.all().delete()
        User.objects.filter(is_superuser=False).delete()  # Garde les superusers

        self.stdout.write(self.style.SUCCESS("   Données supprimées."))

    def create_categories(self):
        """Crée les catégories d'associations."""
        categories_data = [
            {"name": "Sport", "order": 1},
            {"name": "Culture", "order": 2},
            {"name": "Solidarité", "order": 3},
            {"name": "Environnement", "order": 4},
            {"name": "Jeunesse", "order": 5},
            {"name": "Santé", "order": 6},
        ]

        self.stdout.write("[CAT] Création des catégories...")

        for cat_data in categories_data:
            Category.objects.get_or_create(
                name=cat_data["name"], defaults={"order": cat_data["order"]}
            )

        self.categories = list(Category.objects.all())
        self.stdout.write(
            self.style.SUCCESS(f"   {len(self.categories)} catégories créées.")
        )

    def create_users(self, count):
        """Crée les utilisateurs fictifs."""
        self.stdout.write(f"[USER] Création de {count} utilisateurs...")

        users = []
        used_emails = set()

        # Créer 2 superusers
        for i in range(1, 3):
            email = f"admin{i}@example.com"
            user = User.objects.create_superuser(
                email=email,
                password="demo12345",
                first_name=f"Admin{i}",
                last_name="System",
            )
            users.append(user)
            used_emails.add(email)
            self.stdout.write(f"   Superuser créé : {email}")

        # Créer les utilisateurs réguliers
        for i in range(count - 2):  # -2 car on a déjà créé 2 superusers
            first_name = random.choice(self.first_names)
            last_name = random.choice(self.last_names)

            # Générer un email unique
            base_email = f"{first_name.lower()}.{last_name.lower()}@example.com"
            email = base_email
            counter = 1
            while email in used_emails:
                email = f"{first_name.lower()}.{last_name.lower()}{counter}@example.com"
                counter += 1

            used_emails.add(email)

            user = User.objects.create_user(
                email=email,
                password="demo12345",
                first_name=first_name,
                last_name=last_name,
            )
            users.append(user)

        self.stdout.write(self.style.SUCCESS(f"   {count} utilisateurs créés."))
        return users

    def create_associations(self, count, users):
        """Crée les associations fictives."""
        self.stdout.write(f"[ASSO] Création de {count} associations...")

        associations = []
        used_sirets = set()
        used_names = set()

        for i in range(count):
            # Générer un SIRET unique
            while True:
                siret = "".join([str(random.randint(0, 9)) for _ in range(14)])
                if siret not in used_sirets:
                    used_sirets.add(siret)
                    break

            # Générer un nom unique
            while True:
                if random.random() > 0.5:
                    prefix = random.choice(self.association_prefixes)
                    name_core = random.choice(self.association_names)
                    name = f"{prefix} {name_core}"
                else:
                    name = random.choice(self.association_names)

                # Ajouter une ville pour plus de variété
                if random.random() > 0.3:
                    city = random.choice(self.cities)
                    name = f"{name} de {city}"

                if name not in used_names:
                    used_names.add(name)
                    break

            # Générer l'adresse
            street = random.choice(self.streets)
            number = random.randint(1, 150)
            city = random.choice(self.cities)
            postal_code = random.randint(10000, 95999)
            address = f"{number} {street}\n{postal_code} {city}"

            # Déterminer le statut (75% active, 25% pending)
            status = (
                Association.STATUS_ACTIVE
                if random.random() > 0.25
                else Association.STATUS_PENDING
            )

            # Créer l'association
            association = Association.objects.create(
                siret=siret,
                name=name,
                description=self.generate_description(name),
                category=random.choice(self.categories),
                address=address,
                email=f"contact.{name.lower().replace(' ', '-').replace('.', '')[:20]}@example.com",
                phone=f"0{random.randint(1, 9)}{''.join([str(random.randint(0, 9)) for _ in range(8)])}",
                website=f"https://www.{name.lower().replace(' ', '-').replace('.', '')[:20]}.fr"
                if random.random() > 0.3
                else "",
                status=status,
            )

            # Si active, ajouter une date de validation
            if status == Association.STATUS_ACTIVE:
                from django.utils import timezone
                from datetime import timedelta

                association.validated_at = timezone.now() - timedelta(
                    days=random.randint(1, 365)
                )
                association.save()

            associations.append(association)

        # Compter les statuts
        active_count = sum(
            1 for a in associations if a.status == Association.STATUS_ACTIVE
        )
        pending_count = sum(
            1 for a in associations if a.status == Association.STATUS_PENDING
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"   {count} associations créées ({active_count} actives, {pending_count} en attente)."
            )
        )
        return associations

    def generate_description(self, name):
        """Génère une description réaliste pour une association."""
        descriptions = [
            f"{name} est une association dynamique qui œuvre pour la promotion et le développement de ses activités au sein de la communauté locale.",
            f"Depuis plusieurs années, {name} rassemble des passionnés autour de valeurs communes : partage, solidarité et engagement.",
            f"{name} propose diverses activités et événements tout au long de l'année pour tous les publics.",
            f"Notre association {name} a pour mission de créer du lien social et de favoriser l'épanouissement de chacun.",
            f"Rejoignez {name} et participez à nos nombreuses actions menées par une équipe de bénévoles motivés.",
            f"{name} œuvre quotidiennement pour défendre ses valeurs et proposer des activités de qualité à ses adhérents.",
            f"Au sein de {name}, nous croyons en l'importance de l'engagement citoyen et du bénévolat.",
            f"{name} est un lieu d'échange et de rencontre où chacun peut trouver sa place et s'investir selon ses envies.",
        ]
        return random.choice(descriptions)

    def create_memberships(self, associations, users):
        """Crée les liens membres entre utilisateurs et associations."""
        self.stdout.write("[LINK] Création des memberships...")

        total_memberships = 0

        for association in associations:
            # Choisir aléatoirement 3 à 8 membres par association
            num_members = random.randint(3, min(8, len(users)))
            selected_users = random.sample(users, num_members)

            # Le premier est toujours le président
            AssociationMembership.objects.create(
                user=selected_users[0],
                association=association,
                role=AssociationMembership.ROLE_PRESIDENT,
            )
            total_memberships += 1

            # Ajouter éventuellement un trésorier
            if len(selected_users) > 2 and random.random() > 0.3:
                AssociationMembership.objects.create(
                    user=selected_users[1],
                    association=association,
                    role=AssociationMembership.ROLE_TRESORIER,
                )
                total_memberships += 1
                remaining_users = selected_users[2:]
            else:
                remaining_users = selected_users[1:]

            # Ajouter éventuellement un secrétaire
            if remaining_users and random.random() > 0.4:
                AssociationMembership.objects.create(
                    user=remaining_users[0],
                    association=association,
                    role=AssociationMembership.ROLE_SECRETAIRE,
                )
                total_memberships += 1
                remaining_users = remaining_users[1:]

            # Le reste sont des membres simples
            for user in remaining_users:
                AssociationMembership.objects.create(
                    user=user,
                    association=association,
                    role=AssociationMembership.ROLE_MEMBRE,
                )
                total_memberships += 1

        self.stdout.write(
            self.style.SUCCESS(f"   {total_memberships} memberships créés.")
        )
