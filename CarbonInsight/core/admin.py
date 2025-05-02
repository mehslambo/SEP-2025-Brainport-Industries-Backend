from django.contrib import admin
from core.models import (
    User,
    Company,
    CompanyMembership,
)

admin.site.register(User)
admin.site.register(Company)
admin.site.register(CompanyMembership)