from rest_framework import serializers
from core.models import ProductSharingRequest

class ProductSharingRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSharingRequest
        fields = "__all__"

class ProductSharingRequestRequestAccessSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductSharingRequest
        fields = ["requester"]