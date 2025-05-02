from django.contrib.auth import get_user_model, authenticate
from django.http import HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import RedirectView
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.response import Response
from rest_framework import status
from core.models import Company, CompanyMembership, SelfEstimatedProduct, MaterialReference, BoMProduct, \
    BoMProductLineItem

User = get_user_model()

@extend_schema(
    summary="Populate the database with test data",
    description="FOR TESTING PURPOSES ONLY. "
                "Creates four test users, four test companies, and products for them. "
                "Login with admin@example.com and 1234567890. "
                "Password for all other users is the same."
)
@api_view(['POST'])
@permission_classes([AllowAny])
def populate_db(request):
    # Create test users
    admin_user = User.objects.create_user(username="admin@example.com", email="admin@example.com", password="1234567890")
    admin_user.is_superuser = True
    admin_user.is_staff = True
    admin_user.save()
    apple_user_1 = User.objects.create_user(username="apple1@apple.com", email="apple1@apple.com", password="1234567890")
    apple_user_2 = User.objects.create_user(username="apple2@apple.com", email="apple2@apple.com", password="1234567890")
    samsung_user_1 = User.objects.create_user(username="samsung1@samsung.com", email="samsung1@samsung.com", password="1234567890")
    samsung_user_2 = User.objects.create_user(username="samsung2@samsung.com", email="samsung2@samsung.com", password="1234567890")
    corning_user_1 = User.objects.create_user(username="corning1@corning.com", email="corning1@corning.com", password="1234567890")
    corning_user_2 = User.objects.create_user(username="corning2@corning.com", email="corning2@corning.com", password="1234567890")
    tsmc_user_1 = User.objects.create_user(username="tsmc1@tsmc.com", email="tsmc1@tsmc.com", password="1234567890")
    tsmc_user_2 = User.objects.create_user(username="tsmc2@tsmc.com", email="tsmc2@tsmc.com", password="1234567890")


    # Create test companies
    apple = Company.objects.create(
        name="Apple Inc.",
        vat_number="TEST123456",
        business_registration_number="REG123456"
    )
    samsung = Company.objects.create(
        name="Samsung Electronics",
        vat_number="TEST654321",
        business_registration_number="REG654321"
    )
    corning = Company.objects.create(
        name="Corning Inc.",
        vat_number="TEST789012",
        business_registration_number="REG789012"
    )
    tsmc = Company.objects.create(
        name="Taiwan Semiconductor Manufacturing Company",
        vat_number="TEST345678",
        business_registration_number="REG345678"
    )

    # Create company memberships
    CompanyMembership.objects.create(user=admin_user, company=apple)
    CompanyMembership.objects.create(user=admin_user, company=samsung)
    CompanyMembership.objects.create(user=admin_user, company=corning)
    CompanyMembership.objects.create(user=admin_user, company=tsmc)
    CompanyMembership.objects.create(user=apple_user_1, company=apple)
    CompanyMembership.objects.create(user=apple_user_2, company=apple)
    CompanyMembership.objects.create(user=samsung_user_1, company=samsung)
    CompanyMembership.objects.create(user=samsung_user_2, company=samsung)
    CompanyMembership.objects.create(user=corning_user_1, company=corning)
    CompanyMembership.objects.create(user=corning_user_2, company=corning)
    CompanyMembership.objects.create(user=tsmc_user_1, company=tsmc)
    CompanyMembership.objects.create(user=tsmc_user_2, company=tsmc)

    # Add raw materials
    glass_material = MaterialReference.objects.create(name="Glass", co_2_per_kg = 0.5)
    silicon_material = MaterialReference.objects.create(name="Silicon", co_2_per_kg = 0.3)

    # Add products to companies
    processor = SelfEstimatedProduct.objects.create(
        name="A14 processor",
        description="Main processor used in iPhones",
        company=tsmc,
        weight=0.5,
        material=silicon_material
    )
    camera = SelfEstimatedProduct.objects.create(
        name="Camera module",
        description="Camera module used in various phones",
        company=samsung,
        weight=0.2,
        material=glass_material
    )
    display = SelfEstimatedProduct.objects.create(
        name="Display",
        description="Display used in various phones",
        company=samsung,
        weight=0.3,
        material=glass_material
    )
    iphone = BoMProduct.objects.create(
        name="iPhone 17",
        description="Latest iPhone model",
        company=apple
    )
    iphone_line_processor = BoMProductLineItem.objects.create(
        bom_product=iphone,
        product=processor,
        quantity=1
    )
    iphone_line_camera = BoMProductLineItem.objects.create(
        bom_product=iphone,
        product=camera,
        quantity=3
    )
    iphone_line_display = BoMProductLineItem.objects.create(
        bom_product=iphone,
        product=display,
        quantity=1
    )

    # Log in as the admin user
    admin_user = authenticate(request, username="admin@example.com", password="1234567890")

    # Redirect to the admin page
    return redirect(reverse("admin:index"))

@extend_schema(
    summary="Delete entire database",
    description="FOR TESTING PURPOSES ONLY. "
                "Deletes all data from the database. "
                "Use with caution."
)
@api_view(['POST'])
@permission_classes([AllowAny])
def destroy_db(request):
    # Delete all data
    BoMProductLineItem.objects.all().delete()
    BoMProduct.objects.all().delete()
    SelfEstimatedProduct.objects.all().delete()
    MaterialReference.objects.all().delete()
    CompanyMembership.objects.all().delete()
    Company.objects.all().delete()
    User.objects.all().delete()

    return Response({"status": "Database destroyed"}, status=status.HTTP_200_OK)
