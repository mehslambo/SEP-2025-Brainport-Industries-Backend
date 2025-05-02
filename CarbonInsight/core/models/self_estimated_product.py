from django.db import models
from .product import Product

class SelfEstimatedProduct(Product):
    weight = models.FloatField()
    material = models.ForeignKey("MaterialReference", on_delete=models.CASCADE)

    class Meta:
        verbose_name = "Self-estimated Product"
        verbose_name_plural = "Self-estimated Products"

    def calculate_emissions(self):
        return 0

    class Meta:
        verbose_name = "Self-estimated product"
        verbose_name_plural = "Self-estimated products"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} (Self-estimated)"