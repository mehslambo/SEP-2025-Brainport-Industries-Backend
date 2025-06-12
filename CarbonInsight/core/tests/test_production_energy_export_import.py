from io import BytesIO
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from openpyxl import load_workbook

from core.tests.setup_functions import tech_companies_setup
from core.models import (
    ProductionEnergyEmission,
    ProductionEnergyEmissionReference,
    ProductionEnergyEmissionReferenceFactor,
)


class ProductionEnergyEmissionExportTests(APITestCase):
    def setUp(self):
        tech_companies_setup(self)

        # create a reference with one factor
        self.reference = ProductionEnergyEmissionReference.objects.create(common_name="ProdRef")
        ProductionEnergyEmissionReferenceFactor.objects.create(
            emission_reference=self.reference,
            lifecycle_stage="OTHER",
            co_2_emission_factor_biogenic=0.3,
            co_2_emission_factor_non_biogenic=0.7,
        )

        # attach one production energy emission to self.iphone
        self.emission = ProductionEnergyEmission.objects.create(
            parent_product=self.iphone,
            energy_consumption=123.4,
            reference=self.reference,
        )

    def _get_stream_bytes(self, response):
        buffer = BytesIO()
        for chunk in response.streaming_content:
            buffer.write(chunk)
        return buffer.getvalue()

    def test_export_csv(self):
        url = reverse("productionenergyemission-export-csv", args=[self.apple.id, self.iphone.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "text/csv")
        cd = response["Content-Disposition"]
        self.assertIn(self.apple.name, cd)
        self.assertIn(".csv", cd)

        raw = self._get_stream_bytes(response)
        header = raw.decode("utf-8").splitlines()[0]
        self.assertIn("reference", header)
        self.assertIn("energy_consumption", header)

    def test_export_csv_template(self):
        url = reverse("productionenergyemission-export-csv", args=[self.apple.id, self.iphone.id]) + "?template=true"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        raw = self._get_stream_bytes(response)
        header = raw.decode("utf-8").splitlines()[0]
        self.assertIn("reference", header)
        self.assertIn("energy_consumption", header)

    def test_export_xlsx(self):
        url = reverse("productionenergyemission-export-xlsx", args=[self.apple.id, self.iphone.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        cd = response["Content-Disposition"]
        self.assertIn(self.apple.name, cd)
        self.assertIn(".xlsx", cd)

        raw = self._get_stream_bytes(response)
        wb = load_workbook(filename=BytesIO(raw), read_only=True)
        sheet = wb.active
        headers = [cell.value for cell in next(sheet.rows)]
        self.assertIn("reference", headers)
        self.assertIn("energy_consumption", headers)

    def test_export_xlsx_template(self):
        url = reverse("productionenergyemission-export-xlsx", args=[self.apple.id, self.iphone.id]) + "?template=true"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        raw = self._get_stream_bytes(response)
        wb = load_workbook(filename=BytesIO(raw), read_only=True)
        sheet = wb.active
        headers = [cell.value for cell in next(sheet.rows)]
        self.assertIn("reference", headers)
        self.assertIn("energy_consumption", headers)

    def test_export_csv_not_logged_in(self):
        self.client.credentials()
        url = reverse("productionenergyemission-export-csv", args=[self.apple.id, self.iphone.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_export_xlsx_not_logged_in(self):
        self.client.credentials()
        url = reverse("productionenergyemission-export-xlsx", args=[self.apple.id, self.iphone.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
