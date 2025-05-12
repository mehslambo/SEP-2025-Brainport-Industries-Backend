from rest_framework import viewsets
from rest_framework.generics import get_object_or_404
from core.models import Product, ProductBoMLineItem, Company
from core.serializers.product_bom_line_item_serializer import ProductBoMLineItemSerializer

class ProductBoMLineItemViewSet(viewsets.ModelViewSet):
    serializer_class = ProductBoMLineItemSerializer

    def get_parent_company(self):
        # drf-nested-routers stores the company pk in kwargs
        return Company.objects.get(pk=self.kwargs['company_pk'])

    def get_parent_product(self):
        # drf-nested-routers stores the company pk in kwargs
        return Product.objects.get(pk=self.kwargs['product_pk'], supplier=self.get_parent_company())

    def get_queryset(self):
        product = self.get_parent_product()
        qs = ProductBoMLineItem.objects.filter(parent_product=product)
        return qs

    def perform_create(self, serializer):
        product = self.get_parent_product()
        serializer.save(parent_product=product)