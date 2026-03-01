# Configuration et Déploiement

## 🚀 Prérequis

Avant de démarrer, assurez-vous d'avoir :
- Python 3.11+
- pip
- Un environnement virtuel (recommandé)

## 📦 Installation

### 1. Cloner le projet

```bash
git clone https://github.com/votre-org/gestion-anor.git
cd gestion-anor
```

### 2. Créer l'environnement virtuel

```bash
python -m venv env

# Windows
env\Scripts\activate

# Mac/Linux
source env/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

```bash
# Copier le template
cp .env.example .env

# Éditer le fichier avec vos valeurs
nano .env  # ou votre éditeur préféré
```

**⚠️ IMPORTANT : Ne jamais commiter le fichier `.env` !**

### 5. Générer une SECRET_KEY

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copiez la valeur générée dans votre fichier `.env` :
```
SECRET_KEY=votre-cle-generee-ici
```

### 6. Vérifier la configuration

```bash
python scripts/check-env.py
```

### 7. Appliquer les migrations

```bash
python manage.py migrate
```

### 8. Créer un superutilisateur

```bash
python manage.py createsuperuser
```

### 9. Lancer le serveur

```bash
python manage.py runserver
```

## 🔧 Configuration par environnement

### Développement

```env
DEBUG=True
SECRET_KEY=dev-secret-not-for-production
DATABASE_URL=sqlite:///db.sqlite3
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

### Production

```env
DEBUG=False
SECRET_KEY=votre-vrai-secret-key-50-caracteres-min
ALLOWED_HOSTS=votre-domaine.com,www.votre-domaine.com
DATABASE_URL=postgres://user:password@localhost:5432/dbname
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_URL=smtp://user:pass@smtp.gmail.com:587/?tls=True
```

## 🔒 Sécurité

### Vérification avant déploiement

```bash
# Vérifier les secrets
pip install detect-secrets bandit pip-audit
detect-secrets scan
bandit -r .
pip-audit
```

### Points de contrôle

- [ ] `SECRET_KEY` est unique et fort
- [ ] `DEBUG=False` en production
- [ ] `ALLOWED_HOSTS` est configuré
- [ ] HTTPS activé
- [ ] Headers de sécurité activés
- [ ] Base de données PostgreSQL (pas SQLite)
- [ ] Fichiers `.env` non versionnés

## 📝 Variables d'environnement

| Variable | Description | Défaut | Requis |
|----------|-------------|--------|--------|
| `SECRET_KEY` | Clé secrète Django | - | ✅ Oui |
| `DEBUG` | Mode debug | True | Non |
| `ALLOWED_HOSTS` | Hôtes autorisés | - | En prod |
| `DATABASE_URL` | URL base de données | SQLite | Non |
| `EMAIL_BACKEND` | Backend email | Console | Non |
| `SITE_NAME` | Nom du site | ANOR | Non |
| `SUBVENTION_FILES_ROOT` | Dossier fichiers subventions | ~/sub | Non |

## 🐛 Dépannage

### Erreur : ModuleNotFoundError: No module named 'dotenv'

```bash
pip install python-dotenv
```

### Erreur : SECRET_KEY non défini

Vérifiez que le fichier `.env` existe et contient :
```
SECRET_KEY=votre-cle-ici
```

### Erreur : Permission denied sur ~/sub

```bash
mkdir -p ~/sub
chmod 755 ~/sub
```

## 📚 Documentation

- [Django Documentation](https://docs.djangoproject.com/)
- [python-dotenv](https://saurabh-kumar.com/python-dotenv/)
- [Django Deployment Checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/)
