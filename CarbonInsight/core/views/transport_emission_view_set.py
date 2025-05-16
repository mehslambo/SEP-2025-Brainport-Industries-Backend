from rest_framework import viewsets, permissions
from drf_spectacular.utils import extend_schema
from rest_framework.generics import get_object_or_404

from core.models import Company, Product
from core.models.transport_emission import TransportEmission
from core.permissions import ProductSubAPIPermission
from core.serializers.emission_serializers import TransportEmissionSerializer


class TransportEmissionViewSet(viewsets.ModelViewSet):
    queryset = TransportEmission.objects.all()
    serializer_class = TransportEmissionSerializer
    permission_classes = [permissions.IsAuthenticated, ProductSubAPIPermission]

    def get_parent_company(self):
        # drf-nested-routers stores the company pk in kwargs
        return get_object_or_404(Company, pk=self.kwargs['company_pk'])

    def get_parent_product(self):
        # drf-nested-routers stores the company pk in kwargs
        return get_object_or_404(Product, pk=self.kwargs['product_pk'], supplier=self.get_parent_company())

    def get_queryset(self):
        product = self.get_parent_product()
        qs = TransportEmission.objects.filter(parent_product=product)
        return qs

    def perform_create(self, serializer):
        product = self.get_parent_product()
        serializer.save(parent_product=product)

    @extend_schema(tags=["Emissions/Transport"], summary="List all transport emissions")
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Transport"], summary="Retrieve a transport emission")
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Transport"], summary="Create a transport emission")
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Transport"], summary="Update a transport emission")
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Transport"], summary="Partially update a transport emission")
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @extend_schema(tags=["Emissions/Transport"], summary="Delete a transport emission")
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)