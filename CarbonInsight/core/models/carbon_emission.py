from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.db import models
from polymorphic.models import PolymorphicModel

from .bom_product import BoMProduct
from .bom_product_line_item import BoMProductLineItem
from .self_estimated_product import SelfEstimatedProduct

class CarbonEmission(PolymorphicModel):
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    co_2_emission_override = models.FloatField(null=True, blank=True)

    class Meta:
        verbose_name = "Carbon emission"
        verbose_name_plural = "Carbon emissions"

    def clean(self):
        allowed_types = (BoMProduct, BoMProductLineItem, SelfEstimatedProduct)
        if self.content_object and not isinstance(self.content_object, allowed_types):
            raise ValidationError("CarbonEmission can only be attached to BoMProduct, BoMProductLineItem, or SelfEstimatedProduct.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def calculate_emissions(self):
        if self.co_2_emission_override is not None:
            return self.co_2_emission_override
        return NotImplementedError("Subclasses must implement this method")

    def __str__(self):
        return f"{self.content_object} has {self.co_2_emission_override} gCO2e"