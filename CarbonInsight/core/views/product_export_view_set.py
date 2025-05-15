from basyx.aas.adapter.http import JsonResponse
from django.http import FileResponse
from drf_spectacular.utils import extend_schema, OpenApiResponse
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import get_object_or_404

from core.models import Company, Product
from core.permissions import ProductPermission

class ProductExportViewSet(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated, ProductPermission]

    def get_parent_company(self):
        return get_object_or_404(Company, pk=self.kwargs['company_pk'])

    def get_product(self):
        company = self.get_parent_company()
        return get_object_or_404(Product, pk=self.kwargs['product_pk'], supplier=company)

    @extend_schema(
        tags=["Products"],
        summary="Export product to AAS AASX format",
        description=(
            "Export the product data to AAS AASX format. "
            "This includes its PCF and Digital Nameplate. "
            "The AASX file will be returned as a downloadable attachment."
        ),
        responses={
            200: OpenApiResponse(
                response=FileResponse,
                description="AAS AASX file"
            )
        }
    )
    @action(detail=True, methods=["get"])
    def aas_aasx(self, request, *args, **kwargs):
        product = self.get_product()
        file = product.export_to_aas_aasx()
        return FileResponse(
            file,
            as_attachment=True,
            filename=f"{product.name}.aasx"
        )

    @extend_schema(
        tags=["Products"],
        summary="Export product to AAS XML format",
        description=(
            "Export the product data to AAS XML format. "
            "This includes its PCF and Digital Nameplate. "
            "The XML file will be returned as a downloadable attachment."
        ),
        responses={
            200: OpenApiResponse(
                response=bytes,
                description="AAS JSON file"
            )
        }
    )
    @action(detail=True, methods=["get"])
    def aas_xml(self, request, *args, **kwargs):
        product = self.get_product()
        file = product.export_to_aas_xml()
        return FileResponse(
            file,
            as_attachment=True,
            filename=f"{product.name}.xml"
        )

    @extend_schema(
        tags=["Products"],
        summary="Export product to AAS JSON format",
        description=(
            "Export the product data to AAS JSON format. "
            "This includes its PCF and Digital Nameplate. "
            "The JSON file will be returned as a downloadable attachment."
        ),
        responses={
            200: OpenApiResponse(
                response=FileResponse,
                description="AAS JSON file"
            )
        }
    )
    @action(detail=True, methods=["get"])
    def aas_json(self, request, *args, **kwargs):
        product = self.get_product()
        file = product.export_to_aas_json()
        return FileResponse(
            file,
            as_attachment=True,
            filename=f"{product.name}.json"
        )