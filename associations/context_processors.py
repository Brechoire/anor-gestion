"""
Context processors pour l'app associations.
Ajoute automatiquement les breadcrumbs dans le contexte de toutes les vues.
"""

from django.urls import resolve
from django.urls.exceptions import Resolver404


def breadcrumbs_processor(request):
    """
    Génère automatiquement les breadcrumbs basés sur l'URL actuelle.
    À personnaliser selon la structure de l'application.
    """
    breadcrumbs = []

    try:
        resolver = resolve(request.path)
        url_name = resolver.url_name
        app_name = resolver.app_name

        # Fil d'Ariane de base
        breadcrumbs.append({"label": "Accueil", "url": "/"})

        if app_name == "associations":
            breadcrumbs.append({"label": "Espace Associations", "url": None})

            if url_name == "list":
                breadcrumbs.append({"label": "Annuaire", "url": None})
            elif url_name == "my_list":
                breadcrumbs.append({"label": "Mes Associations", "url": None})
            elif url_name == "create":
                breadcrumbs.append(
                    {
                        "label": "Mes Associations",
                        "url": "/associations/mes-associations/",
                    }
                )
                breadcrumbs.append({"label": "Créer", "url": None})
            elif url_name == "detail":
                breadcrumbs.append({"label": "Annuaire", "url": "/associations/"})
                # Le label sera remplacé par le nom de l'association dans la vue
                breadcrumbs.append({"label": "Détail", "url": None})
            elif url_name == "update":
                breadcrumbs.append(
                    {
                        "label": "Mes Associations",
                        "url": "/associations/mes-associations/",
                    }
                )
                breadcrumbs.append({"label": "Modifier", "url": None})
            elif url_name == "admin_validation_list":
                breadcrumbs.append({"label": "Admin", "url": None})
                breadcrumbs.append({"label": "Validation", "url": None})
            elif url_name == "admin_validate":
                breadcrumbs.append({"label": "Admin", "url": None})
                breadcrumbs.append(
                    {"label": "Validation", "url": "/associations/admin/validation/"}
                )
                breadcrumbs.append({"label": "Valider", "url": None})

    except Resolver404:
        pass

    return {
        "breadcrumbs": breadcrumbs,
    }
