#!/usr/bin/env python3
"""
Script de vérification de l'environnement avant déploiement.
Vérifie que toutes les variables d'environnement requises sont configurées.
"""

import os
import sys


def check_environment():
    """Vérifie la configuration de l'environnement."""
    print("🔍 Vérification de la configuration de l'environnement...\n")

    errors = []
    warnings = []

    # Variables requises
    required_vars = [
        ("SECRET_KEY", "Clé secrète Django (50 caractères minimum recommandé)"),
    ]

    # Variables optionnelles mais recommandées
    recommended_vars = [
        ("DEBUG", "Mode debug (True/False)"),
        ("ALLOWED_HOSTS", "Hôtes autorisés (séparés par des virgules)"),
        ("DATABASE_URL", "URL de connexion à la base de données"),
        ("EMAIL_BACKEND", "Backend email (console.EmailBackend pour dev)"),
        ("SITE_NAME", "Nom du site"),
    ]

    # Vérifier les variables requises
    print("✅ Variables requises:")
    for var, description in required_vars:
        value = os.environ.get(var)
        if not value:
            errors.append(f"❌ {var}: {description} - NON DÉFINI")
        elif "change-me" in value.lower() or "django-insecure" in value.lower():
            errors.append(f"❌ {var}: Utilise une valeur par défaut non sécurisée")
        else:
            masked = value[:8] + "..." if len(value) > 8 else value
            print(f"   ✓ {var}: {masked}")

    # Vérifier les variables recommandées
    print("\nℹ️  Variables recommandées:")
    for var, description in recommended_vars:
        value = os.environ.get(var)
        if value:
            print(f"   ✓ {var}: {value}")
        else:
            warnings.append(f"⚠️  {var}: {description} - Utilise la valeur par défaut")

    # Vérifications spécifiques
    print("\n🔒 Vérifications de sécurité:")

    # DEBUG en production
    debug = os.environ.get("DEBUG", "").lower()
    environment = os.environ.get("ENVIRONMENT", "").lower()

    if environment == "production":
        if debug in ["true", "1", "yes"]:
            errors.append("❌ DEBUG=True en production !")
        else:
            print("   ✓ DEBUG désactivé en production")

        if not os.environ.get("ALLOWED_HOSTS"):
            errors.append("❌ ALLOWED_HOSTS non défini en production !")
        else:
            print("   ✓ ALLOWED_HOSTS configuré")
    else:
        print("   ℹ️  Mode développement détecté")

    # Afficher les résultats
    print("\n" + "=" * 60)

    if errors:
        print("\n❌ Erreurs critiques:")
        for error in errors:
            print(f"   {error}")

    if warnings:
        print("\n⚠️  Avertissements:")
        for warning in warnings:
            print(f"   {warning}")

    if not errors and not warnings:
        print("\n✅ Configuration parfaite !")
        return 0
    elif not errors:
        print("\n✅ Configuration acceptable (avec avertissements)")
        return 0
    else:
        print("\n❌ Configuration invalide - Corrigez les erreurs avant de continuer")
        print("\n💡 Astuce: Copiez .env.example vers .env et configurez les variables")
        return 1


if __name__ == "__main__":
    sys.exit(check_environment())
