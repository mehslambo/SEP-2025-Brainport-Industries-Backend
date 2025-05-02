from django.db import models

from .energy_source import EnergySource


class ManufacturingCarbonEmissionReference(models.Model):
    energy_source = models.CharField(
        max_length=20,
        choices=EnergySource.choices,
        default=EnergySource.ELECTRICITY,
    )
    co_2_factor = models.FloatField()