from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model

from core.models import (
    Company, 
    CompanyMembership,
    SelfAssessment,
    ManufacturingData,
    SupplyChain,
    SupplierData,
    CarbonFootprintResult
)
from core.services.carbon_footprint_calculator import CarbonFootprintCalculator

User = get_user_model()

class CarbonFootprintCalculationTest(TestCase):
    """Test the carbon footprint calculation engine"""
    
    def setUp(self):
        # Create a user
        self.user = User.objects.create_user(username='testuser', password='testpass')
        
        # Create a company
        self.company = Company.objects.create(name='Test Company')
        CompanyMembership.objects.create(user=self.user, company=self.company)
        
        # Create a self-assessment
        self.assessment = SelfAssessment.objects.create(
            company=self.company,
            created_by=self.user,
            industry_sector='Manufacturing - Electronics',
            employee_count='11-50',
            location='Eindhoven, Netherlands',
            has_environmental_policy=True,
            is_complete=True
        )
        
        # Create manufacturing data
        self.manufacturing = ManufacturingData.objects.create(
            self_assessment=self.assessment,
            product_type='Electronic Component',
            annual_production=10000,
            production_unit='units',
            electricity_consumption=50000,  # kWh
            electricity_renewable_percentage=20,
            fuel_consumption=5000,  # liters
            fuel_type='diesel',
            water_consumption=1000,  # m³
            waste_production=2000,  # kg
            recycled_waste_percentage=30,
            is_complete=True
        )
        
        # Create supply chain
        self.supply_chain = SupplyChain.objects.create(
            self_assessment=self.assessment,
            has_suppliers=True,
            is_complete=True
        )
        
        # Create supplier data
        self.supplier = SupplierData.objects.create(
            supply_chain=self.supply_chain,
            name='Supplier Co.',
            component='Printed Circuit Boards',
            shares_co2_data=True,
            data_format='manual',
            carbon_footprint=5000,  # kg CO2e
            carbon_footprint_unit='kg CO2e',
            use_estimates=False
        )
    
    def test_calculator_initialization(self):
        """Test that calculator correctly loads data"""
        calculator = CarbonFootprintCalculator(self.assessment.id)
        
        self.assertEqual(calculator.self_assessment.id, self.assessment.id)
        self.assertEqual(calculator.manufacturing_data.id, self.manufacturing.id)
        self.assertEqual(calculator.supply_chain.id, self.supply_chain.id)
        self.assertEqual(len(calculator.suppliers), 1)
        self.assertEqual(calculator.suppliers[0].id, self.supplier.id)
    
    def test_calculation_creates_result(self):
        """Test that calculation creates a carbon footprint result"""
        # Make sure no result exists yet
        self.assertFalse(CarbonFootprintResult.objects.filter(self_assessment=self.assessment).exists())
        
        # Run calculation
        calculator = CarbonFootprintCalculator(self.assessment.id)
        result = calculator.calculate()
        
        # Verify result was created
        self.assertIsNotNone(result)
        self.assertEqual(result.self_assessment.id, self.assessment.id)
        
        # Verify result has all required fields
        self.assertGreater(result.total_carbon_footprint, 0)
        self.assertGreater(result.carbon_intensity, 0)
        self.assertGreater(result.circularity_index, 0)
        self.assertGreater(result.direct_operations_emissions, 0)
        self.assertGreater(result.purchased_electricity_emissions, 0)
        self.assertGreater(result.supply_chain_emissions, 0)
    
    def test_recommendations_generation(self):
        """Test that recommendations are generated"""
        calculator = CarbonFootprintCalculator(self.assessment.id)
        result = calculator.calculate()
        
        # Check that recommendations were created
        self.assertTrue(result.recommendations.exists())
        
        # Each recommendation should have required fields
        for rec in result.recommendations.all():
            self.assertIsNotNone(rec.title)
            self.assertIsNotNone(rec.description)
            self.assertGreater(rec.potential_reduction, 0)
    
    def test_dpp_generation(self):
        """Test DPP generation process"""
        calculator = CarbonFootprintCalculator(self.assessment.id)
        result = calculator.generate_dpp()
        
        # Verify DPP was marked as generated
        self.assertTrue(result.dpp_generated)
        self.assertIsNotNone(result.dpp_file_path)
        self.assertIn(f"dpp_{self.assessment.id}", result.dpp_file_path)


class CarbonFootprintAPITest(APITestCase):
    """Test the carbon footprint API endpoints"""
    
    def setUp(self):
        # Create a user and get authentication token
        self.user = User.objects.create_user(username='apiuser', password='testpass')
        
        # Log in and get token
        url = reverse('token_obtain_pair')
        resp = self.client.post(
            url,
            {
                'username': 'apiuser',
                'password': 'testpass'
            },
            format='json'
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.access_token = resp.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        
        # Create a company
        self.company = Company.objects.create(name='API Test Company')
        CompanyMembership.objects.create(user=self.user, company=self.company)
    
    def test_create_self_assessment(self):
        """Test creating a self-assessment via API"""
        url = reverse('self-assessment-list')
        data = {
            'industry_sector': 'Manufacturing - Electronics',
            'employee_count': '11-50',
            'location': 'Eindhoven, Netherlands',
            'has_environmental_policy': True
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify assessment was created for the user's company
        assessment_id = response.data['id']
        assessment = SelfAssessment.objects.get(id=assessment_id)
        self.assertEqual(assessment.company, self.company)
        self.assertEqual(assessment.created_by, self.user)
    
    def test_complete_assessment_workflow(self):
        """Test the complete end-to-end assessment workflow"""
        # 1. Create a self-assessment
        url = reverse('complete-assessment-list')
        data = {
            'self_assessment': {
                'industry_sector': 'Manufacturing - Electronics',
                'employee_count': '11-50',
                'location': 'Eindhoven, Netherlands',
                'has_environmental_policy': True
            },
            'manufacturing_data': {
                'product_type': 'Electronic Component',
                'annual_production': 10000,
                'electricity_consumption': 50000,
                'electricity_renewable_percentage': 20,
                'fuel_consumption': 5000,
                'fuel_type': 'diesel',
                'water_consumption': 1000,
                'waste_production': 2000,
                'recycled_waste_percentage': 30
            },
            'supply_chain': {
                'has_suppliers': True
            },
            'suppliers': [
                {
                    'name': 'Supplier Co.',
                    'component': 'Printed Circuit Boards',
                    'shares_co2_data': True,
                    'data_format': 'manual',
                    'carbon_footprint': 5000,
                    'carbon_footprint_unit': 'kg CO2e',
                    'use_estimates': False
                }
            ]
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify the complete assessment was created
        self.assessment_id = response.data['self_assessment']['id']
        
        # For a real implementation, we'd trigger the calculation here
        # and test the results endpoint. For now, we'll simulate that:
        calculator = CarbonFootprintCalculator(self.assessment_id)
        result = calculator.calculate()
        
        # Verify result was created
        self.assertIsNotNone(result)
        
        # In a real implementation, we'd test the API endpoint for 
        # retrieving the results