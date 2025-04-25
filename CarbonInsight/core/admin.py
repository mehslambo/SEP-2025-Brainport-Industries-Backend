from django.contrib import admin
from core.models import (
    User, 
    Company, 
    CompanyMembership,
    
    SelfAssessment,
    ManufacturingData,
    SupplyChain,
    SupplierData,
    CarbonFootprintResult,
    ReductionRecommendation
)

admin.site.register(User)
admin.site.register(Company)
admin.site.register(CompanyMembership)

admin.site.register(SelfAssessment)
admin.site.register(ManufacturingData)
admin.site.register(SupplyChain)
admin.site.register(SupplierData)
admin.site.register(CarbonFootprintResult)
admin.site.register(ReductionRecommendation)