from rest_framework import viewsets, permissions
from drf_spectacular.utils import extend_schema
from rest_framework.generics import get_object_or_404

from core.models import Company, Product
from core.models.material_emission import MaterialEmission
from core.permissions import ProductSubAPIPermission
from core.serializers.emission_serializers import MaterialEmissionSerializer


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

    @extend_schema(tags=["Emissions/Material"], summary="List all material emissions")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Material"], summary="Retrieve a material emission")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Material"], summary="Create a material emission")
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Material"], summary="Update a material emission")
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Material"], summary="Partially update a material emission")
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Material"], summary="Delete a material emission")
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)