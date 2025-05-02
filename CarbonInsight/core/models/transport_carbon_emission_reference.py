from django.db import models

from .transport_mode import TransportMode


class TransportCarbonEmissionReference(models.Model):
    energy_source = models.CharField(
        max_length=20,
        choices=TransportMode.choices,
        default=TransportMode.ROAD_ELECTRIC,
    )
    co_2_factor = models.FloatField()