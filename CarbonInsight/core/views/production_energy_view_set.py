from rest_framework import viewsets, permissions
from drf_spectacular.utils import extend_schema
from rest_framework.generics import get_object_or_404

from core.models import Company, Product
from core.models.production_energy_emission import ProductionEnergyEmission
from core.permissions import ProductSubAPIPermission
from core.serializers.emission_serializers import ProductionEnergyEmissionSerializer


class ProductionEnergyEmissionViewSet(viewsets.ModelViewSet):
    queryset = ProductionEnergyEmission.objects.all()
    serializer_class = ProductionEnergyEmissionSerializer
    permission_classes = [permissions.IsAuthenticated, ProductSubAPIPermission]

    def get_parent_company(self):
        # drf-nested-routers stores the company pk in kwargs
        return get_object_or_404(Company, pk=self.kwargs['company_pk'])

    def get_parent_product(self):
        # drf-nested-routers stores the company pk in kwargs
        return get_object_or_404(Product, pk=self.kwargs['product_pk'], supplier=self.get_parent_company())

    def get_queryset(self):
        product = self.get_parent_product()
        qs = ProductionEnergyEmission.objects.filter(parent_product=product)
        return qs

    def perform_create(self, serializer):
        product = self.get_parent_product()
        serializer.save(parent_product=product)

    @extend_schema(tags=["Emissions/Production energy"], summary="List all production energy emissions")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Production energy"], summary="Retrieve a production energy emission")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Production energy"], summary="Create a production energy emission")
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Production energy"], summary="Update a production energy emission")
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Production energy"], summary="Partially update a production energy emission")
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Production energy"], summary="Delete a production energy emission")
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)