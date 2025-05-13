from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from .emission import Emission
from .emission_trace import EmissionTrace
from .lifecycle_stage import LifecycleStage


class TransportEmission(Emission):
    distance = models.FloatField(
        validators=[MinValueValidator(0.0)],
    )
    weight = models.FloatField(
        validators=[MinValueValidator(0.0)],
    )
    reference = models.ForeignKey(
        "TransportEmissionReference",
        on_delete=models.CASCADE,
        related_name="transport_emissions",
    )

    @property
    def tkg(self):
        return self.weight * self.distance

    def calculate_emissions(self) -> EmissionTrace:
        reference_emission_trace = self.reference.calculate_emissions()

        # Multiply by the factor
        reference_multiplied_factor = reference_emission_trace * self.tkg
        reference_multiplied_factor.label = f"Transport emission for "
        if self.line_items.exists():
            for line_item in self.line_items.all():
                reference_multiplied_factor.label += f"{line_item.line_item_product.name}, "
            reference_multiplied_factor.label = reference_multiplied_factor.label.strip(", ")
        else:
            reference_multiplied_factor.label += f"{self.parent_product.name}"
        reference_multiplied_factor.methodology = f"{self.weight}kg * {self.distance}km * {self.reference.name}"

        return reference_multiplied_factor
    calculate_emissions.short_description = "Emissions"

    class Meta:
        verbose_name = "Transport emission"
        verbose_name_plural = "Transport emissions"

    def __str__(self):
        if self.line_items.exists():
            out = f"{self.tkg}tkm (Transport) for "
            for line_item in self.line_items.all():
                 out += f"{line_item.line_item_product.name}, "
            return out.strip(", ")
        return f"{self.tkg}tkm (Transport) for {self.parent_product.name}"

class TransportEmissionReference(models.Model):
    common_name = models.CharField(max_length=255, null=True, blank=True)
    technical_name = models.CharField(max_length=255, null=True, blank=True)

    @property
    def name(self) -> str:
        if self.common_name is not None:
            return self.common_name
        if self.technical_name is not None:
            return self.technical_name
        # This return exists to prevent Django from crashing
        # when the changes exist solely in memory.
        return "MISSING BOTH COMMON AND TECHNICAL NAME"

    class Meta:
        verbose_name = "Transport emission reference"
        verbose_name_plural = "Transport emission references"
        constraints = [
            models.CheckConstraint(
                check=Q(common_name__isnull=False) | Q(technical_name__isnull=False),
                name='common_or_technical_name_not_null_transport_emission_reference'
            ),
        ]

    def calculate_emissions(self) -> EmissionTrace:
        root = EmissionTrace(label=f"Transport emission reference {self.name}")
        # Go through all factors and add them to the root
        for factor in self.reference_factors.all():
            root.emissions_subtotal[factor.lifecycle_stage] = factor.co_2_emission_factor
        return root

    def __str__(self):
        return self.name

class TransportEmissionReferenceFactor(models.Model):
    emission_reference = models.ForeignKey(
        "TransportEmissionReference",
        on_delete=models.CASCADE,
        related_name="reference_factors",
    )
    lifecycle_stage = models.CharField(
        max_length=255,
        choices=LifecycleStage.choices,
        default=LifecycleStage.OTHER,
    )
    co_2_emission_factor = models.FloatField()

    class Meta:
        verbose_name = "Transport emission reference factor"
        verbose_name_plural = "Transport emission reference factors"
        unique_together = ("emission_reference", "lifecycle_stage")