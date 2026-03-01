# App Accounts - Gestion des utilisateurs

Cette application Django gère l'authentification et la gestion des profils utilisateurs avec une approche **TDD (Test Driven Development)**.

## Fonctionnalités

- **Authentification par email** (pas de nom d'utilisateur)
- **Inscription** avec nom, prénom, email et mot de passe
- **Connexion/Déconnexion**
- **CRUD complet du profil** :
  - Affichage du profil
  - Modification du profil (nom, prénom, email)
  - Suppression du compte
- **Gestion des mots de passe** :
  - Changement de mot de passe
  - Réinitialisation par email (mot de passe oublié)

## Architecture

### Structure

```
accounts/
├── admin.py              # Configuration de l'admin Django
├── apps.py               # Configuration de l'app
├── forms.py              # Formulaires (inscription, profil, etc.)
├── managers.py           # Manager personnalisé pour User
├── models.py             # Modèle User avec email comme identifiant
├── urls.py               # URLs de l'application
├── views.py              # Vues (CBV)
├── tests/                # Tests (TDD)
│   ├── test_models.py    # Tests du modèle
│   ├── test_forms.py     # Tests des formulaires
│   └── test_views.py     # Tests des vues
├── migrations/
│   └── 0001_initial.py   # Migration initiale
```

### Templates

```
templates/
├── base.html                              # Template de base
└── accounts/
    ├── login.html                         # Connexion
    ├── register.html                      # Inscription
    ├── logout.html                        # Déconnexion
    ├── profile.html                       # Profil utilisateur
    ├── profile_edit.html                  # Modification du profil
    ├── profile_delete.html                # Suppression du compte
    ├── password_change.html               # Changement de mot de passe
    ├── password_change_done.html          # Confirmation
    ├── password_reset.html                # Demande de réinitialisation
    ├── password_reset_done.html           # Email envoyé
    ├── password_reset_confirm.html        # Nouveau mot de passe
    ├── password_reset_complete.html       # Réinitialisation terminée
    ├── password_reset_email.html          # Template d'email
    └── password_reset_subject.txt         # Sujet de l'email
```

### Static files

```
static/
└── accounts/
    ├── css/
    │   └── style.css      # Styles CSS séparés
    └── js/
        └── main.js        # JavaScript séparé
```

## Installation

1. **Ajouter l'app dans `INSTALLED_APPS`** :
```python
INSTALLED_APPS = [
    ...
    'accounts',
    ...
]
```

2. **Configurer le modèle utilisateur** dans `settings.py` :
```python
AUTH_USER_MODEL = 'accounts.User'
```

3. **Configurer les redirections** :
```python
LOGIN_REDIRECT_URL = 'accounts:profile'
LOGOUT_REDIRECT_URL = 'accounts:login'
```

4. **Inclure les URLs** dans `urls.py` principal :
```python
path('accounts/', include('accounts.urls')),
```

5. **Créer les migrations** :
```bash
python manage.py makemigrations accounts
python manage.py migrate
```

## Utilisation

### URLs disponibles

| URL | Nom | Description |
|-----|-----|-------------|
| `/accounts/login/` | `accounts:login` | Connexion |
| `/accounts/logout/` | `accounts:logout` | Déconnexion |
| `/accounts/register/` | `accounts:register` | Inscription |
| `/accounts/profile/` | `accounts:profile` | Profil (connecté) |
| `/accounts/profile/edit/` | `accounts:profile_edit` | Modifier profil |
| `/accounts/profile/delete/` | `accounts:profile_delete` | Supprimer compte |
| `/accounts/password/change/` | `accounts:password_change` | Changer mot de passe |
| `/accounts/password/reset/` | `accounts:password_reset` | Mot de passe oublié |

## Tests

L'application suit une approche **TDD** avec 30 tests couvrant :

- **Modèle User** : 11 tests
- **Formulaires** : 6 tests
- **Vues** : 13 tests

### Exécuter les tests

```bash
# Tous les tests
pytest accounts/tests/ -v

# Tests des modèles uniquement
pytest accounts/tests/test_models.py -v

# Tests des formulaires
pytest accounts/tests/test_forms.py -v

# Tests des vues
pytest accounts/tests/test_views.py -v

# Avec couverture
coverage run -m pytest accounts/tests/
coverage report
```

## Configuration Email

En développement, les emails sont affichés dans la console :

```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

En production, configurez un vrai backend email (SMTP, SendGrid, etc.).

## Sécurité

Cette application implémente les bonnes pratiques de sécurité du skill `@skills/security-check` :

- ✅ Validation des emails
- ✅ Validation des mots de passe (Django validators)
- ✅ Protection CSRF sur tous les formulaires
- ✅ Redirection après connexion/déconnexion
- ✅ Messages de confirmation pour les actions destructrices
- ✅ Emails normalisés en minuscules
- ✅ Contrainte d'unicité sur l'email

## Bonnes pratiques Django

Conforme au skill `@skills/django-best-practices` :

- ✅ Modèle User personnalisé avec `AUTH_USER_MODEL`
- ✅ Class-Based Views
- ✅ Formulaires Django avec validation
- ✅ Templates avec héritage (`{% extends %}`)
- ✅ URLs avec noms et namespace
- ✅ Tests avec pytest-django
- ✅ Séparation des fichiers statiques (CSS/JS)

## Dépendances

```
Django>=4.2
pytest-django>=4.5
```

## Licence

MIT
