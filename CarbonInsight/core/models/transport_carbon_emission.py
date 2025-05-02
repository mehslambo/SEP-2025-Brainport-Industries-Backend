from django.db import models

from .carbon_emission import CarbonEmission
from .transport_mode import TransportMode


class TransportCarbonEmission(CarbonEmission):
    distance = models.FloatField(null=True, blank=True)
    transport_mode = models.CharField(
        max_length=20,
        choices=TransportMode.choices,
        default=TransportMode.ROAD_ELECTRIC,
    )

    def calculate_emissions(self):
        return 0

    class Meta:
        verbose_name = "Transport carbon emission"
        verbose_name_plural = "Transport carbon emissions"

    def __str__(self):
        return f"{self.distance} {self.transport_mode} (Transport) for {self.content_object}"