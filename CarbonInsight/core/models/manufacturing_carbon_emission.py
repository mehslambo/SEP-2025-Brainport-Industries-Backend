from django.db import models

from .carbon_emission import CarbonEmission
from .energy_source import EnergySource


class ManufacturingCarbonEmission(CarbonEmission):
    energy_consumption = models.FloatField()
    energy_source = models.CharField(
        max_length=20,
        choices=EnergySource.choices,
        default=EnergySource.ELECTRICITY,
    )

    class Meta:
        verbose_name = "Manufacturing carbon emission"
        verbose_name_plural = "Manufacturing carbon emissions"

    def calculate_emissions(self):
        return 0

    def __str__(self):
        return f"{self.energy_consumption} {self.energy_source} (Manufacturing) for {self.content_object}"