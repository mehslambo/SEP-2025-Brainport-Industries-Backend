from rest_framework import viewsets, permissions
from drf_spectacular.utils import extend_schema
from rest_framework.generics import get_object_or_404

from core.models import Company, Product
from core.models.user_energy_emission import UserEnergyEmission
from core.permissions import ProductSubAPIPermission
from core.serializers.emission_serializers import UserEnergyEmissionSerializer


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

    @extend_schema(tags=["Emissions/User energy"], summary="List all user energy emissions")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/User energy"], summary="Retrieve a user energy emission")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/User energy"], summary="Create a user energy emission")
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/User energy"], summary="Update a user energy emission")
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/User energy"], summary="Partially update a user energy emission")
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/User energy"], summary="Delete a user energy emission")
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)