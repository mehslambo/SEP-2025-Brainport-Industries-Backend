from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from core.models import Product, Company
from core.serializers.product_serializer import ProductSerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        company_id = self.kwargs.get("company_pk")
        return Product.objects.filter(supplier_id=company_id).all()

    def perform_create(self, serializer):
        company_pk = self.kwargs.get("company_pk")
        company = Company.objects.get(pk=company_pk)
        serializer.save(supplier=company)

    @extend_schema(
        summary="Create a new product",
        description=(
            "Create a new product with the given details with `company_pk` as the supplier."
        )
    )
    def create(self, *args, **kwargs):
        return super().create(*args, **kwargs)

    @extend_schema(
        summary="Retrieve all products",
        description=(
            "Retrieve the details of all products with `company_pk` as the supplier."
        )
    )
    def list(self, *args, **kwargs):
        return super().list(*args, **kwargs)

    @extend_schema(
        summary="Retrieve a specific product",
        description=(
            "Retrieve the details of a specific product by its ID."
        )
    )
    def retrieve(self, *args, **kwargs):
        return super().retrieve(*args, **kwargs)

    @extend_schema(
        summary="Partially update a specific product's details",
        description=(
            "Update the details of a specific product by its ID. "
            "Only the fields that are provided in the request body will be updated."
        )
    )
    def partial_update(self, *args, **kwargs):
        return super().partial_update(*args, **kwargs)

    @extend_schema(
        summary="Update a specific product's details",
        description=(
            "Update the details of a specific product by its ID. "
            "All fields will be updated with the provided values."
        )
    )
    def update(self, *args, **kwargs):
        return super().update(*args, **kwargs)

    @extend_schema(
        summary="Delete a specific product",
        description=(
            "Delete a specific product by its ID."
        )
    )
    def destroy(self, *args, **kwargs):
        return super().destroy(*args, **kwargs)

