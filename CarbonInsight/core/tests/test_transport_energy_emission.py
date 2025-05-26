from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from core.models.company import Company
from core.models.company_membership import CompanyMembership
from core.models.product import Product
from core.models.transport_emission import (
    TransportEmission,
    TransportEmissionReference,
    TransportEmissionReferenceFactor,
)

User = get_user_model()


class TransportEmissionAPITests(APITestCase):
    def setUp(self):
        self.red_company_user1 = User.objects.create_user(username="1@redcompany.com", email="1@redcompany.com", password="1234567890")

        url = reverse("token_obtain_pair")
        resp = self.client.post(
            url, {"username": "1@redcompany.com", "password": "1234567890"}, format="json"
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.access_token = resp.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access_token}")

        self.red_company = Company.objects.create(
            name="Red company BV",
            vat_number="VATRED",
            business_registration_number="NL123456"
        )
        self.green_company = Company.objects.create(
            name="Green company BV",
            vat_number="VATGREEN",
            business_registration_number="NL654321"
        )

        CompanyMembership.objects.create(user=self.red_company_user1, company=self.red_company)

        self.red_company_product1 = Product.objects.create(
            name="Red Product 1",
            description="Description for Red Product 1",
            supplier=self.red_company,
            manufacturer_name="Red Manufacturer",
            manufacturer_country="NL",
            manufacturer_city="Eindhoven",
            manufacturer_street="Street 1",
            manufacturer_zip_code="1234AB",
            year_of_construction=2025,
            family="General",
            sku="REDPROD001",
            is_public=True
        )

        self.green_company_product1 = Product.objects.create(
            name="Green Product 1",
            description="Description for Green Product 1",
            supplier=self.green_company,
            manufacturer_name="Green Manufacturer",
            manufacturer_country="NL",
            manufacturer_city="Utrecht",
            manufacturer_street="Street 3",
            manufacturer_zip_code="9012EF",
            year_of_construction=2025,
            family="General",
            sku="GRNPROD001",
            is_public=True
        )

        self.transport_ref_truck = TransportEmissionReference.objects.create(
            common_name="Truck Transport"
        )
        TransportEmissionReferenceFactor.objects.create(
            emission_reference=self.transport_ref_truck,
            lifecycle_stage="A1A3",
            co_2_emission_factor=0.1
        )

        self.existing_transport_emission_red_product = TransportEmission.objects.create(
            parent_product=self.red_company_product1,
            distance=100.0,
            weight=1000.0,
            reference=self.transport_ref_truck,
        )

        self.existing_transport_emission_green_product = TransportEmission.objects.create(
            parent_product=self.green_company_product1,
            distance=50.0,
            weight=2000.0,
            reference=self.transport_ref_truck,
        )

    def test_create_transport_emission_unauthenticated(self):
        self.client.credentials()
        url = reverse(
            "product-transport-emissions-list",
            args=[self.red_company.id, self.red_company_product1.id]
        )
        data = {
            "distance": 150.0,
            "weight": 500.0,
            "reference": self.transport_ref_truck.id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_transport_emission_authenticated_authorized(self):
        url = reverse(
            "product-transport-emissions-list",
            args=[self.red_company.id, self.red_company_product1.id]
        )
        data = {
            "distance": 150.0,
            "weight": 500.0,
            "reference": self.transport_ref_truck.id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(TransportEmission.objects.count(), 3)

    def test_create_transport_emission_authenticated_unauthorized(self):
        url = reverse(
            "product-transport-emissions-list",
            args=[self.green_company.id, self.green_company_product1.id]
        )
        data = {
            "distance": 150.0,
            "weight": 500.0,
            "reference": self.transport_ref_truck.id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_transport_emission_invalid_data(self):
        url = reverse(
            "product-transport-emissions-list",
            args=[self.red_company.id, self.red_company_product1.id]
        )
        data = {
            "distance": -5.0,
            "weight": 500.0,
            "reference": self.transport_ref_truck.id,
        }
        response = self.client.post(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_get_transport_emissions_list_unauthenticated(self):
        self.client.credentials()
        url = reverse(
            "product-transport-emissions-list",
            args=[self.red_company.id, self.red_company_product1.id]
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_transport_emissions_list_authenticated_authorized(self):
        url = reverse(
            "product-transport-emissions-list",
            args=[self.red_company.id, self.red_company_product1.id]
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.existing_transport_emission_red_product.id)

    def test_get_transport_emissions_list_authenticated_unauthorized(self):
        url = reverse(
            "product-transport-emissions-list",
            args=[self.green_company.id, self.green_company_product1.id]
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_get_transport_emission_detail_unauthenticated(self):
        self.client.credentials()
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.red_company.id, self.red_company_product1.id, self.existing_transport_emission_red_product.id]
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_get_transport_emission_detail_authenticated_authorized(self):
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.red_company.id, self.red_company_product1.id, self.existing_transport_emission_red_product.id]
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.existing_transport_emission_red_product.id)

    def test_get_transport_emission_detail_authenticated_unauthorized(self):
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.green_company.id, self.green_company_product1.id, self.existing_transport_emission_green_product.id]
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_put_transport_emission_unauthenticated(self):
        self.client.credentials()
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.red_company.id, self.red_company_product1.id, self.existing_transport_emission_red_product.id]
        )
        data = {
            "distance": 200.0,
            "weight": 750.0,
            "reference": self.transport_ref_truck.id,
        }
        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_put_transport_emission_authenticated_authorized(self):
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.red_company.id, self.red_company_product1.id, self.existing_transport_emission_red_product.id]
        )
        data = {
            "distance": 200.0,
            "weight": 750.0,
            "reference": self.transport_ref_truck.id,
        }
        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.existing_transport_emission_red_product.refresh_from_db()
        self.assertEqual(self.existing_transport_emission_red_product.distance, 200.0)
        self.assertEqual(self.existing_transport_emission_red_product.weight, 750.0)

    def test_put_transport_emission_authenticated_unauthorized(self):
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.green_company.id, self.green_company_product1.id, self.existing_transport_emission_green_product.id]
        )
        data = {
            "distance": 100.0,
            "weight": 1500.0,
            "reference": self.transport_ref_truck.id,
        }
        response = self.client.put(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patch_transport_emission_unauthenticated(self):
        self.client.credentials()
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.red_company.id, self.red_company_product1.id, self.existing_transport_emission_red_product.id]
        )
        data = {"distance": 180.0}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_patch_transport_emission_authenticated_authorized(self):
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.red_company.id, self.red_company_product1.id, self.existing_transport_emission_red_product.id]
        )
        data = {"distance": 180.0}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.existing_transport_emission_red_product.refresh_from_db()
        self.assertEqual(self.existing_transport_emission_red_product.distance, 180.0)

    def test_patch_transport_emission_authenticated_unauthorized(self):
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.green_company.id, self.green_company_product1.id, self.existing_transport_emission_green_product.id]
        )
        data = {"distance": 75.0}
        response = self.client.patch(url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_transport_emission_unauthenticated(self):
        self.client.credentials()
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.red_company.id, self.red_company_product1.id, self.existing_transport_emission_red_product.id]
        )
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(TransportEmission.objects.count(), 2)

    def test_delete_transport_emission_authenticated_authorized(self):
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.red_company.id, self.red_company_product1.id, self.existing_transport_emission_red_product.id]
        )
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(TransportEmission.objects.count(), 1)

    def test_delete_transport_emission_authenticated_unauthorized(self):
        url = reverse(
            "product-transport-emissions-detail",
            args=[self.green_company.id, self.green_company_product1.id, self.existing_transport_emission_green_product.id]
        )
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(TransportEmission.objects.count(), 2)