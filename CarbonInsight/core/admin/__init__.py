import sys

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from core.models import *
from .company_admin import CompanyAdmin
from .company_membership_admin import CompanyMembershipAdmin
from .product_admin import ProductAdmin

admin.site.register(BoMProduct)
admin.site.register(BoMProductLineItem)
admin.site.register(CarbonEmission)
admin.site.register(Company, CompanyAdmin)
admin.site.register(CompanyMembership, CompanyMembershipAdmin)
admin.site.register(ManufacturingCarbonEmission)
admin.site.register(ManufacturingCarbonEmissionReference)
admin.site.register(MaterialReference)
admin.site.register(Product, ProductAdmin)
admin.site.register(ProductSharingRequest)
admin.site.register(SelfEstimatedProduct)
admin.site.register(TransportCarbonEmission)
admin.site.register(User, UserAdmin)

if 'runserver' in sys.argv:
    admin.site.site_header = "CarbonInsight Admin [Local build]"
    admin.site.site_title = "CarbonInsight Admin [Local build]"
else:
    admin.site.site_header = "CarbonInsight Admin [Production]"
    admin.site.site_title = "CarbonInsight Admin [Production]"
admin.site.index_title = "Welcome to the CarbonInsight admin portal"