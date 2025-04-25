from core.models.carbon_footprint import (
    SelfAssessment,
    ManufacturingData,
    SupplyChain,
    SupplierData,
    CarbonFootprintResult,
    ReductionRecommendation,
)


class CarbonFootprintCalculator:
    """
    Service class for calculating carbon footprints based on
    assessment data. Follows the calculation methodology outlined
    in the IDTA PCF Calculation Method.
    """

    # Emission factors (values are placeholders and should be replaced with actual values)
    EMISSION_FACTORS = {
        "electricity": {
            "default": 0.475,  # kg CO2e per kWh (global average)
            "renewable": 0.05,  # kg CO2e per kWh for renewable sources
        },
        "fuel": {
            "diesel": 2.68,  # kg CO2e per liter
            "natural_gas": 2.03,  # kg CO2e per m³
            "propane": 1.53,  # kg CO2e per liter
            "coal": 2.42,  # kg CO2e per kg
            "other": 2.50,  # kg CO2e per liter/m³ (default)
        },
        "water": 0.344,  # kg CO2e per m³
        "waste": {
            "landfill": 0.58,  # kg CO2e per kg waste
            "recycled": 0.25,  # kg CO2e per kg waste
        },
    }

    def __init__(self, self_assessment_id):
        """Initialize with a self-assessment ID"""
        self.self_assessment_id = self_assessment_id
        self.self_assessment = None
        self.manufacturing_data = None
        self.supply_chain = None
        self.suppliers = []

        # Load all the data
        self.load_data()

    def load_data(self):
        """Load all the required data from the database"""
        try:
            self.self_assessment = SelfAssessment.objects.get(
                id=self.self_assessment_id
            )
            self.manufacturing_data = ManufacturingData.objects.get(
                self_assessment=self.self_assessment
            )

            try:
                self.supply_chain = SupplyChain.objects.get(
                    self_assessment=self.self_assessment
                )
                if self.supply_chain.has_suppliers:
                    self.suppliers = SupplierData.objects.filter(
                        supply_chain=self.supply_chain
                    )
            except SupplyChain.DoesNotExist:
                # Create a default supply chain with no suppliers
                self.supply_chain = SupplyChain.objects.create(
                    self_assessment=self.self_assessment,
                    has_suppliers=False,
                    is_complete=True,
                )

        except (SelfAssessment.DoesNotExist, ManufacturingData.DoesNotExist) as e:
            raise ValueError(f"Missing required data: {str(e)}")

    def calculate(self):
        """
        Calculate the carbon footprint and create or update the result
        Returns the CarbonFootprintResult instance
        """
        # Calculate emissions from manufacturing operations
        operations_emissions = self._calculate_operations_emissions()

        # Calculate emissions from electricity
        electricity_emissions = self._calculate_electricity_emissions()

        # Calculate emissions from supply chain
        supply_chain_emissions = self._calculate_supply_chain_emissions()

        # Calculate total emissions
        total_emissions = (
            operations_emissions + electricity_emissions + supply_chain_emissions
        )

        # Calculate carbon intensity
        carbon_intensity = 0
        if self.manufacturing_data.annual_production > 0:
            carbon_intensity = (
                total_emissions * 1000
            ) / self.manufacturing_data.annual_production

        # Calculate circularity index
        circularity_index = self._calculate_circularity_index()

        # Create or update the carbon footprint result
        result, created = CarbonFootprintResult.objects.update_or_create(
            self_assessment=self.self_assessment,
            defaults={
                "total_carbon_footprint": total_emissions,
                "carbon_intensity": carbon_intensity,
                "circularity_index": circularity_index,
                "direct_operations_emissions": operations_emissions,
                "purchased_electricity_emissions": electricity_emissions,
                "supply_chain_emissions": supply_chain_emissions,
            },
        )

        # Generate recommendations
        self._generate_recommendations(result)

        return result

    def _calculate_operations_emissions(self):
        """Calculate emissions from direct operations (fuel, water, waste)"""
        data = self.manufacturing_data

        # Fuel emissions
        fuel_factor = self.EMISSION_FACTORS["fuel"].get(
            data.fuel_type, self.EMISSION_FACTORS["fuel"]["other"]
        )
        fuel_emissions = data.fuel_consumption * fuel_factor

        # Water emissions
        water_emissions = data.water_consumption * self.EMISSION_FACTORS["water"]

        # Waste emissions
        # Calculate based on percentage recycled vs landfill
        recycled_waste = data.waste_production * (data.recycled_waste_percentage / 100)
        landfill_waste = data.waste_production - recycled_waste

        waste_emissions = (
            recycled_waste * self.EMISSION_FACTORS["waste"]["recycled"]
            + landfill_waste * self.EMISSION_FACTORS["waste"]["landfill"]
        )

        # Convert to tons
        total_operations_emissions = (
            fuel_emissions + water_emissions + waste_emissions
        ) / 1000

        return total_operations_emissions

    def _calculate_electricity_emissions(self):
        """Calculate emissions from electricity consumption"""
        data = self.manufacturing_data

        # Calculate based on renewable percentage
        renewable_electricity = data.electricity_consumption * (
            data.electricity_renewable_percentage / 100
        )
        non_renewable_electricity = data.electricity_consumption - renewable_electricity

        electricity_emissions = (
            renewable_electricity * self.EMISSION_FACTORS["electricity"]["renewable"]
            + non_renewable_electricity
            * self.EMISSION_FACTORS["electricity"]["default"]
        )

        # Convert to tons
        return electricity_emissions / 1000

    def _calculate_supply_chain_emissions(self):
        """
        Calculate emissions from the supply chain
        Either use actual supplier data or estimate based on industry averages
        """
        if not self.supply_chain.has_suppliers:
            # If no suppliers, use a default percentage based on industry
            # This is a very simplified approach and should be replaced with more accurate modeling
            operations_emissions = self._calculate_operations_emissions()
            electricity_emissions = self._calculate_electricity_emissions()
            direct_emissions = operations_emissions + electricity_emissions

            # Assuming supply chain typically accounts for 60% of total emissions in manufacturing
            supply_chain_emissions = (direct_emissions / 0.4) - direct_emissions
            return supply_chain_emissions

        # If we have suppliers, calculate based on their data
        total_supply_chain_emissions = 0

        for supplier in self.suppliers:
            if supplier.shares_co2_data and supplier.carbon_footprint:
                # Use the provided carbon footprint data
                # Convert to tons if needed
                if supplier.carbon_footprint_unit == "kg CO2e":
                    supplier_emissions = supplier.carbon_footprint / 1000
                else:
                    supplier_emissions = supplier.carbon_footprint

                total_supply_chain_emissions += supplier_emissions
            else:
                # Estimate based on component/material type
                # This is a placeholder - real implementation should use a look-up table
                # or probably a more sophisticated estimation method
                estimated_emissions = 2.5  # tons CO2e (placeholder)
                total_supply_chain_emissions += estimated_emissions

        return total_supply_chain_emissions

    def _calculate_circularity_index(self):
        """
        Calculate the circularity index (0-100)
        This is a simplified calculation and should be replaced with a more comprehensive model
        """
        data = self.manufacturing_data

        # Start with the recycled waste percentage
        circularity_index = data.recycled_waste_percentage

        # Adjust based on renewable energy percentage
        circularity_index = (
            circularity_index + data.electricity_renewable_percentage
        ) / 2

        # Supplier circularity would also be factored in with a more comprehensive model

        return circularity_index

    def _generate_recommendations(self, result):
        """
        Generate AI-powered recommendations for reducing carbon footprint
        This is a simplified version with predefined recommendations
        A real implementation would use more sophisticated analysis
        """
        # Clear existing recommendations
        ReductionRecommendation.objects.filter(carbon_footprint_result=result).delete()

        data = self.manufacturing_data
        recommendations = []

        # Recommendation for renewable energy
        if data.electricity_renewable_percentage < 50:
            renewable_potential = (50 - data.electricity_renewable_percentage) / 100
            potential_reduction = (
                renewable_potential * result.purchased_electricity_emissions
            )

            recommendations.append(
                {
                    "title": "Increase Renewable Energy Usage",
                    "description": (
                        f"Increasing your renewable energy percentage from {data.electricity_renewable_percentage}% "
                        f"to 50% could reduce your carbon footprint significantly."
                    ),
                    "potential_reduction": potential_reduction,
                }
            )

        # Recommendation for waste reduction
        if data.recycled_waste_percentage < 70:
            waste_potential = (70 - data.recycled_waste_percentage) / 100
            waste_emissions = (data.waste_production / 1000) * self.EMISSION_FACTORS[
                "waste"
            ]["landfill"]
            potential_reduction = waste_potential * waste_emissions

            recommendations.append(
                {
                    "title": "Improve Waste Recycling",
                    "description": (
                        f"Increasing your waste recycling from {data.recycled_waste_percentage}% "
                        f"to 70% would reduce landfill emissions."
                    ),
                    "potential_reduction": potential_reduction,
                }
            )

        # Recommendation for supplier engagement
        if self.supply_chain.has_suppliers and result.supply_chain_emissions > 0:
            potential_reduction = (
                result.supply_chain_emissions * 0.15
            )  # Assume 15% potential reduction

            recommendations.append(
                {
                    "title": "Supplier Engagement Program",
                    "description": (
                        "Working collaboratively with your top suppliers to implement carbon "
                        "reduction strategies could reduce your supply chain emissions by up to 15%."
                    ),
                    "potential_reduction": potential_reduction,
                }
            )

        # Create recommendation objects
        for rec in recommendations:
            ReductionRecommendation.objects.create(
                carbon_footprint_result=result,
                title=rec["title"],
                description=rec["description"],
                potential_reduction=rec["potential_reduction"],
            )

        return recommendations

    def generate_dpp(self):
        """
        Generate a Digital Product Passport in AAS format
        This is a placeholder - real implementation would create an actual AASX file
        """
        # Make sure we have a result
        try:
            result = CarbonFootprintResult.objects.get(
                self_assessment=self.self_assessment
            )
        except CarbonFootprintResult.DoesNotExist:
            # Calculate if we don't have a result yet
            result = self.calculate()

        # Placeholder for DPP generation logic
        # In a real implementation, this would create an AASX file using the BaSyx SDK

        # Update the result with DPP information
        result.dpp_generated = True
        result.dpp_file_path = f"/storage/dpp_{self.self_assessment.id}.aasx"
        result.save()

        return result
