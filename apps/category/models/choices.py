from django.db import models


# <<------------------------------------ Category Type Choices ---------------------------------------->>
class CategoryTypeChoices(models.TextChoices):
    GROCERY = "grocery", "Grocery"
    MEDICINE = "medicine", "Medicine"
    BOTH = "both", "Both"
    OTHER = "other", "Other"
