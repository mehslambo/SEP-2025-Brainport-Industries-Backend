from django.db import models

class EnergySource(models.TextChoices):
    ELECTRICITY = "Electricity", "Electricity"
    NATURAL_GAS = "Natural Gas", "Natural Gas"
    COAL = "Coal", "Coal"
    OIL = "Oil", "Oil"
    RENEWABLES = "Renewables", "Renewables"