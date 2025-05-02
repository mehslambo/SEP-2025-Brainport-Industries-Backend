from django.db import models
from .product import Product

class MaterialReference(models.Model):
    name = models.CharField(max_length=255)
    co_2_per_kg = models.FloatField()

    class Meta:
        verbose_name = "Material reference value"
        verbose_name_plural = "Material reference values"
        ordering = ["name"]

    def __str__(self):
        return self.name