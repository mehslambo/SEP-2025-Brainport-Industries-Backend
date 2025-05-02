from django.db import models
from polymorphic.models import PolymorphicModel
from django.contrib.contenttypes.fields import GenericRelation



class Product(PolymorphicModel):
    name = models.CharField(max_length=255)
    company = models.ForeignKey(
        "Company",
        on_delete=models.CASCADE,
        related_name="products",
    )
    description = models.TextField(null=True, blank=True)
    manufacturer = models.CharField(max_length=255)
    sku = models.CharField(max_length=255)
    carbon_emissions = GenericRelation("CarbonEmission")

    def calculate_emissions(self):
        raise NotImplementedError("Subclasses must implement this method")

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["name"]

    def __str__(self):
        return self.name
