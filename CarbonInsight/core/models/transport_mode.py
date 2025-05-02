from django.db import models

class TransportMode(models.TextChoices):
    AIR = "Air", "Air"
    ROAD_DIESEL = "Road (diesel)", "Road (diesel)",
    ROAD_GAS = "Road (gas)", "Road (gas)"
    ROAD_ELECTRIC = "Road (electric)", "Road (electric)"
    RAIL = "Rail", "Rail"
    WATER = "Water", "Water"
    OTHER = "Other", "Other"
