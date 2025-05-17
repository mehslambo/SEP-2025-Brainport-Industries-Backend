from rest_framework import viewsets, permissions
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from rest_framework.generics import get_object_or_404

from core.models import Company, Product
from core.models.material_emission import MaterialEmission
from core.permissions import ProductSubAPIPermission
from core.serializers.emission_serializers import MaterialEmissionSerializer

@extend_schema(
    parameters=[
        OpenApiParameter(
            name="company_pk",
            type=int,
            location="path",
            description="Primary key of the parent Company",
        ),
        OpenApiParameter(
            name="product_pk",
            type=int,
            location="path",
            description="Primary key of the parent Product",
        ),
    ],
)
@extend_schema_view(
    list=extend_schema(
        tags=["Emissions/Material"],
        summary="List all material emissions",
        description="Retrieve a list of all material emissions associated with a specific product."
    ),
    retrieve=extend_schema(
        tags=["Emissions/Material"],
        summary="Retrieve a material emission",
        description="Retrieve the details of a specific material emission by its ID."
    ),
    create=extend_schema(
        tags=["Emissions/Material"],
        summary="Create a material emission",
        description="Create a new material emission associated with a specific product."
    ),
    update=extend_schema(
        tags=["Emissions/Material"],
        summary="Update a material emission",
        description="Update the details of a specific material emission by its ID."
    ),
    partial_update=extend_schema(
        tags=["Emissions/Material"],
        summary="Partially update a material emission",
        description="Partially update the details of a specific material emission by its ID."
    ),
    destroy=extend_schema(
        tags=["Emissions/Material"],
        summary="Delete a material emission",
        description="Delete a specific material emission by its ID."
    ),
)
class MaterialEmissionViewSet(viewsets.ModelViewSet):
    queryset = MaterialEmission.objects.all()
    serializer_class = MaterialEmissionSerializer
    permission_classes = [permissions.IsAuthenticated, ProductSubAPIPermission]

    def get_parent_company(self):
        # drf-nested-routers stores the company pk in kwargs
        return get_object_or_404(Company, pk=self.kwargs['company_pk'])

    def get_parent_product(self):
        # drf-nested-routers stores the company pk in kwargs
        return get_object_or_404(Product, pk=self.kwargs['product_pk'], supplier=self.get_parent_company())

    def get_queryset(self):
        product = self.get_parent_product()
        qs = MaterialEmission.objects.filter(parent_product=product)
        return qs

    def perform_create(self, serializer):
        product = self.get_parent_product()
        serializer.save(parent_product=product)