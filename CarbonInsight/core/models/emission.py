from django.db import models
from polymorphic.models import PolymorphicModel

from .lifecycle_stage import LifecycleStage


class Emission(PolymorphicModel):
    parent_product = models.ForeignKey("Product", on_delete=models.CASCADE, related_name="emissions")
    quantity = models.FloatField(default=1)
    line_items = models.ManyToManyField(
        "ProductBoMLineItem",
        through="EmissionBoMLink",
        related_name="emissions",
    )

    class Meta:
        verbose_name = "Emission"
        verbose_name_plural = "Emissions"

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def calculate_emissions(self) -> dict[LifecycleStage, float]:
        if False:  # TODO: Replace with lookup on EmissionOverrideFactor. If any factors exist, return them instead.
            return {LifecycleStage.OTHER: 0}
        return self.get_real_instance().calculate_emissions()
    calculate_emissions.short_description = "Emissions"

    def __str__(self):
        return f"{self.parent_product.name} has {self.calculate_emissions()} gCO2e"
    
class EmissionOverrideFactor(models.Model):
    emission = models.ForeignKey(
        "Emission",
        on_delete=models.CASCADE,
        related_name="override_factors",
    )
    lifecycle_stage = models.CharField(
        max_length=255,
        choices=LifecycleStage.choices,
        default=LifecycleStage.OTHER,
    )
    co_2_emission_factor = models.FloatField()