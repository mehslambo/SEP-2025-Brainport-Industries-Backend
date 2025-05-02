from django.contrib import admin
from core.models import *

admin.site.register(BoMProduct)
admin.site.register(BoMProductLineItem)
admin.site.register(CarbonEmission)
admin.site.register(Company)
admin.site.register(CompanyMembership)
admin.site.register(ManufacturingCarbonEmission)
admin.site.register(ManufacturingCarbonEmissionReference)
admin.site.register(MaterialReference)
admin.site.register(Product)
admin.site.register(ProductSharingRequest)
admin.site.register(SelfEstimatedProduct)
admin.site.register(TransportCarbonEmission)
admin.site.register(User)