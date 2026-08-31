from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "product_code",
        "name",
        "category",
        "brand",
        "price",
        "quantity",
        "barcode",
        "created_at",
    )

    search_fields = (
        "product_code",
        "barcode",
        "name",
        "category",
        "brand",
    )

    list_filter = (
        "category",
        "brand",
        "created_at",
    )

    ordering = (
        "-created_at",
    )