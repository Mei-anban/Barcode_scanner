from django.db import models


class Product(models.Model):

    product_code = models.CharField(
        max_length=100,
        unique=True
    )

    barcode = models.CharField(
        max_length=100,
        unique=True
    )

    barcode_image = models.ImageField(
        upload_to="barcodes/",
        blank=True,
        null=True
    )

    name = models.CharField(
        max_length=200
    )

    category = models.CharField(
        max_length=100,
        blank=True
    )

    brand = models.CharField(
        max_length=100,
        blank=True
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    quantity = models.PositiveIntegerField(
        default=0
    )

    description = models.TextField(
        blank=True
    )

    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.product_code}"