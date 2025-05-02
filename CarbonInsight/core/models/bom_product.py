from django.db import models
from .product import Product

class BoMProduct(Product):
    class Meta:
        verbose_name = "BoM product"
        verbose_name_plural = "BoM products"

    def calculate_emissions(self):
        return 0

    def __str__(self):
        return f"{self.name} (BoM)"