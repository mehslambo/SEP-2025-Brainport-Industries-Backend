from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from polymorphic.models import PolymorphicModel

class BoMProductLineItem(PolymorphicModel):
    bom_product = models.ForeignKey(
        "BoMProduct",
        on_delete=models.CASCADE,
        related_name="line_items",
    )
    product = models.ForeignKey(
        "Product",
        on_delete=models.CASCADE,
        related_name="bom_line_items",
    )
    quantity = models.FloatField()
    carbon_emissions = GenericRelation("CarbonEmission")

    class Meta:
        verbose_name = "BoM line item"
        verbose_name_plural = "BoM line items"

    def __str__(self):
        return f"{self.bom_product.name}/{self.product.name} x{self.quantity}"