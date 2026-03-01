from django.contrib import admin
from .models import Category, Association


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "order", "created_at"]
    list_editable = ["order"]
    search_fields = ["name"]


@admin.register(Association)
class AssociationAdmin(admin.ModelAdmin):
    list_display = ["name", "siret", "category", "status", "created_at"]
    list_filter = ["status", "category", "created_at"]
    search_fields = ["name", "siret", "email"]
    readonly_fields = ["created_at", "updated_at", "validated_at"]
    fieldsets = (
        (
            "Informations générales",
            {"fields": ("siret", "name", "category", "description", "status")},
        ),
        ("Contact", {"fields": ("address", "email", "phone", "website")}),
        (
            "Président",
            {
                "fields": (
                    "president_first_name",
                    "president_last_name",
                    "president_email",
                    "president_phone",
                )
            },
        ),
        (
            "Trésorier",
            {
                "fields": (
                    "tresorier_first_name",
                    "tresorier_last_name",
                    "tresorier_email",
                    "tresorier_phone",
                )
            },
        ),
        (
            "Trésorier adjoint",
            {
                "fields": (
                    "tresorier_adj_first_name",
                    "tresorier_adj_last_name",
                    "tresorier_adj_email",
                    "tresorier_adj_phone",
                )
            },
        ),
        (
            "Secrétaire",
            {
                "fields": (
                    "secretaire_first_name",
                    "secretaire_last_name",
                    "secretaire_email",
                    "secretaire_phone",
                )
            },
        ),
        (
            "Secrétaire adjoint",
            {
                "fields": (
                    "secretaire_adj_first_name",
                    "secretaire_adj_last_name",
                    "secretaire_adj_email",
                    "secretaire_adj_phone",
                )
            },
        ),
        (
            "Validation",
            {"fields": ("validated_at", "validated_by"), "classes": ("collapse",)},
        ),
        ("Dates", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )
