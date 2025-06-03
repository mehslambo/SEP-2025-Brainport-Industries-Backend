from rest_framework.generics import get_object_or_404
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, OpenApiTypes
from rest_framework import viewsets, serializers, status # Added serializers here
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.models import Product, ProductBoMLineItem, Company
from core.permissions import ProductSubAPIPermission
from core.serializers.product_bom_line_item_serializer import ProductBoMLineItemSerializer
from core.views.mixins.company_mixin import CompanyMixin
from core.views.mixins.product_mixin import ProductMixin

class ProductBoMLineItemCreateRequestSerializer(serializers.Serializer):
    quantity = serializers.FloatField(min_value=0, required=True, help_text="Quantity of the product in the BoM.")
    line_item_product_id = serializers.IntegerField(required=True, help_text="ID of the linked product.")

class ProductBoMLineItemUpdateRequestSerializer(serializers.Serializer):
    quantity = serializers.FloatField(min_value=0, required=True, help_text="New quantity of the product.")

class ProductBoMLineItemPartialUpdateRequestSerializer(serializers.Serializer):
    quantity = serializers.FloatField(min_value=0, required=True, help_text="New quantity of the product.")

@extend_schema(
    parameters=[
        OpenApiParameter(name='company_pk', location=OpenApiParameter.PATH, required=True, type=OpenApiTypes.INT, description='A unique integer value identifying this company.'),
        OpenApiParameter(name='product_pk', location=OpenApiParameter.PATH, required=True, type=OpenApiTypes.INT, description='A unique integer value identifying this product.'),
    ],
)
@extend_schema_view(
    list=extend_schema(
        tags=["Product BoM line items"],
        summary="List all BoM line items for a product",
        description="Retrieves a list of all Bill of Materials (BoM) line items associated with a specific product."
    ),
    retrieve=extend_schema(
        tags=["Product BoM line items"],
        summary="Retrieve a BoM line item",
        description="Retrieves details of a specific BoM line item."
    ),
    create=extend_schema(
        tags=["Product BoM line items"],
        summary="Create a new BoM line item for a product",
        description="Create a new BoM line item for a specific product. ",
        request=ProductBoMLineItemCreateRequestSerializer, # Use the new serializer
        responses={status.HTTP_201_CREATED: ProductBoMLineItemSerializer}, # Response uses your main serializer
    ),
    update=extend_schema(
        tags=["Product BoM line items"],
        summary="Update a BoM line item for a product",
        description="Update a specific BoM line item for a product. Only 'quantity' can be updated.",
        request=ProductBoMLineItemUpdateRequestSerializer,
        responses={status.HTTP_200_OK: ProductBoMLineItemSerializer},
    ),
    partial_update=extend_schema(
        tags=["Product BoM line items"],
        summary="Partially update a BoM line item for a product",
        description="Partially update a specific BoM line item for a product. Only 'quantity' can be updated.",
        request=ProductBoMLineItemPartialUpdateRequestSerializer,
        responses={status.HTTP_200_OK: ProductBoMLineItemSerializer},
    ),
    destroy=extend_schema(
        tags=["Product BoM line items"],
        summary="Delete a BoM line item",
        description="Deletes a specific BoM line item.",
        responses={status.HTTP_204_NO_CONTENT: None},
    ),
)
class ProductBoMLineItemViewSet(
    CompanyMixin,
    ProductMixin,
    viewsets.ModelViewSet
):
    queryset = ProductBoMLineItem.objects.none()
    serializer_class = ProductBoMLineItemSerializer
    permission_classes = [IsAuthenticated, ProductSubAPIPermission]

    def get_queryset(self):
        product = self.get_parent_product()
        return ProductBoMLineItem.objects.filter(parent_product=product)

    def perform_create(self, serializer):
        product = self.get_parent_product()
        serializer.save(parent_product=product)