from django.db import models

class ModifierType(models.TextChoices):
    SCRAP_RATE = "Scrap Rate", "Scrap Rate"
    RECYCLING_RATE = "Recycling Rate", "Recycling Rate"
    REUSE_RATE = "Reuse Rate", "Reuse Rate"
    OTHER_RATE = "Other Rate", "Other Rate"
