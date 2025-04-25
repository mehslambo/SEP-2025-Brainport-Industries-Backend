from django.db import models
from .user import User
from .company import Company

class SelfAssessment(models.Model):
    """
    Stores the self-assessment data for a company.
    This represents Step 1 in the PCF calculation process.
    """
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='self_assessments')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_assessments')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Company profile
    industry_sector = models.CharField(max_length=100)
    employee_count = models.CharField(max_length=20)
    location = models.CharField(max_length=200)
    annual_revenue = models.CharField(max_length=50, blank=True, null=True)
    has_environmental_policy = models.BooleanField(default=False)
    
    # Status tracking
    is_complete = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Self-Assessment for {self.company.name}"


class ManufacturingData(models.Model):
    """
    Stores manufacturing data related to a self-assessment.
    This represents Step 2 in the PCF calculation process.
    """
    self_assessment = models.OneToOneField(
        SelfAssessment, 
        on_delete=models.CASCADE,
        related_name='manufacturing_data'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Manufacturing process data
    product_type = models.CharField(max_length=100)
    annual_production = models.PositiveIntegerField(help_text="Number of units produced annually")
    production_unit = models.CharField(max_length=20, default="units")
    
    # Energy usage
    electricity_consumption = models.FloatField(help_text="Annual electricity consumption in kWh")
    electricity_renewable_percentage = models.FloatField(
        default=0.0,
        help_text="Percentage of electricity from renewable sources (0-100)"
    )
    
    # Fuel usage
    FUEL_TYPES = [
        ('diesel', 'Diesel'),
        ('natural_gas', 'Natural Gas'),
        ('propane', 'Propane'),
        ('coal', 'Coal'),
        ('other', 'Other')
    ]
    fuel_consumption = models.FloatField(help_text="Annual fuel consumption in liters or m³")
    fuel_type = models.CharField(max_length=20, choices=FUEL_TYPES, default='diesel')
    
    # Resources
    water_consumption = models.FloatField(help_text="Annual water consumption in m³")
    
    # Waste
    waste_production = models.FloatField(help_text="Annual waste production in kg")
    recycled_waste_percentage = models.FloatField(
        default=0.0,
        help_text="Percentage of waste that is recycled (0-100)"
    )
    
    # Status tracking
    is_complete = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Manufacturing Data for {self.self_assessment.company.name}"


class SupplyChain(models.Model):
    """
    Stores supply chain information for a self-assessment.
    This represents Step 3 in the PCF calculation process.
    """
    self_assessment = models.OneToOneField(
        SelfAssessment,
        on_delete=models.CASCADE,
        related_name='supply_chain'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    has_suppliers = models.BooleanField(default=True)
    
    # Status tracking
    is_complete = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Supply Chain for {self.self_assessment.company.name}"


class SupplierData(models.Model):
    """
    Stores data about individual suppliers in the supply chain.
    Each supplier contributes to the overall carbon footprint calculation.
    """
    supply_chain = models.ForeignKey(
        SupplyChain,
        on_delete=models.CASCADE,
        related_name='suppliers'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Supplier information
    name = models.CharField(max_length=200)
    component = models.CharField(max_length=200, help_text="Component or material supplied")
    
    # Carbon data availability
    shares_co2_data = models.BooleanField(default=False)
    
    # Data format options
    DATA_FORMATS = [
        ('dpp_aasx', 'Digital Product Passport (AASX)'),
        ('other_digital', 'Other Digital Format'),
        ('manual', 'Manual Data Entry'),
        ('none', 'No Data Available (Using Estimates)')
    ]
    data_format = models.CharField(
        max_length=20, 
        choices=DATA_FORMATS,
        default='none',
        blank=True,
        null=True
    )
    
    # If direct data is provided
    carbon_footprint = models.FloatField(blank=True, null=True)
    carbon_footprint_unit = models.CharField(max_length=20, blank=True, null=True, default='kg CO2e')
    
    # If using estimates
    use_estimates = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.name} (Supplier for {self.supply_chain.self_assessment.company.name})"


class CarbonFootprintResult(models.Model):
    """
    Stores the calculated carbon footprint results.
    This represents Step 4 in the PCF calculation process.
    """
    self_assessment = models.OneToOneField(
        SelfAssessment,
        on_delete=models.CASCADE,
        related_name='carbon_footprint_result'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Overall results
    total_carbon_footprint = models.FloatField(help_text="Total carbon footprint in tons CO2e")
    carbon_intensity = models.FloatField(help_text="Carbon intensity in kg CO2e per unit")
    circularity_index = models.FloatField(help_text="Circularity index as percentage (0-100)")
    
    # Breakdown by category
    direct_operations_emissions = models.FloatField(help_text="Emissions from direct operations in tons CO2e")
    purchased_electricity_emissions = models.FloatField(help_text="Emissions from purchased electricity in tons CO2e")
    supply_chain_emissions = models.FloatField(help_text="Emissions from the supply chain in tons CO2e")
    
    # Digital Product Passport
    dpp_generated = models.BooleanField(default=False)
    dpp_file_path = models.CharField(max_length=500, blank=True, null=True)
    
    def __str__(self):
        return f"Carbon Footprint Results for {self.self_assessment.company.name}"


class ReductionRecommendation(models.Model):
    """
    Stores AI-generated recommendations for reducing carbon footprint.
    """
    carbon_footprint_result = models.ForeignKey(
        CarbonFootprintResult,
        on_delete=models.CASCADE,
        related_name='recommendations'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    potential_reduction = models.FloatField(help_text="Potential reduction in tons CO2e")
    
    def __str__(self):
        return f"{self.title} for {self.carbon_footprint_result.self_assessment.company.name}"