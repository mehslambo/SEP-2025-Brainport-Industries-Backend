from rest_framework import serializers
from core.models import Company

from .mixins.unique_constraint_validator_mixin import UniqueConstraintValidatorMixin
from .user_serializer import UserSerializer


class CompanySerializer(UniqueConstraintValidatorMixin, serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ("id", "name", "vat_number", "business_registration_number")
