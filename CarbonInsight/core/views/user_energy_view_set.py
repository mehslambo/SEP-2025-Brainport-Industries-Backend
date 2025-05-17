from rest_framework import viewsets, permissions
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from rest_framework.generics import get_object_or_404

from core.models import Company, Product
from core.models.user_energy_emission import UserEnergyEmission
from core.permissions import ProductSubAPIPermission
from core.serializers.emission_serializers import UserEnergyEmissionSerializer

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
        tags=["Emissions/User energy"],
        summary="List all user energy emissions",
        description="Retrieve a list of all user energy emissions associated with a specific product."
    ),
    retrieve=extend_schema(
        tags=["Emissions/User energy"],
        summary="Retrieve a user energy emission",
        description="Retrieve the details of a specific user energy emission by its ID."
    ),
    create=extend_schema(
        tags=["Emissions/User energy"],
        summary="Create a user energy emission",
        description="Create a new user energy emission associated with a specific product."
    ),
    update=extend_schema(
        tags=["Emissions/User energy"],
        summary="Update a user energy emission",
        description="Update the details of a specific user energy emission by its ID."
    ),
    partial_update=extend_schema(
        tags=["Emissions/User energy"],
        summary="Partially update a user energy emission",
        description="Partially update the details of a specific user energy emission by its ID."
    ),
    destroy=extend_schema(
        tags=["Emissions/User energy"],
        summary="Delete a user energy emission",
        description="Delete a specific user energy emission by its ID."
    ),
)
class UserEnergyEmissionViewSet(viewsets.ModelViewSet):
    queryset = UserEnergyEmission.objects.all()
    serializer_class = UserEnergyEmissionSerializer
    permission_classes = [permissions.IsAuthenticated, ProductSubAPIPermission]

    def get_parent_company(self):
        # drf-nested-routers stores the company pk in kwargs
        return get_object_or_404(Company, pk=self.kwargs['company_pk'])

    def get_parent_product(self):
        # drf-nested-routers stores the company pk in kwargs
        return get_object_or_404(Product, pk=self.kwargs['product_pk'], supplier=self.get_parent_company())

    def get_queryset(self):
        product = self.get_parent_product()
        qs = UserEnergyEmission.objects.filter(parent_product=product)
        return qs

    def perform_create(self, serializer):
        product = self.get_parent_product()
        serializer.save(parent_product=product)