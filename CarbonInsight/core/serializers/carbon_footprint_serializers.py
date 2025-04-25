from rest_framework import serializers
from core.models.carbon_footprint import (
    SelfAssessment,
    ManufacturingData,
    SupplyChain,
    SupplierData,
    CarbonFootprintResult,
    ReductionRecommendation,
)
from .user_serializer import UserSerializer
from .company_serializer import CompanySerializer


class SelfAssessmentSerializer(serializers.ModelSerializer):
    """Serializer for the SelfAssessment model"""

    company = CompanySerializer(read_only=True)
    created_by = UserSerializer(read_only=True)

    class Meta:
        model = SelfAssessment
        fields = [
            "id",
            "company",
            "created_by",
            "created_at",
            "updated_at",
            "industry_sector",
            "employee_count",
            "location",
            "annual_revenue",
            "has_environmental_policy",
            "is_complete",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def create(self, validated_data):
        # Extract the company from the request context
        company = self.context["request"].user.companies.first()
        if not company:
            raise serializers.ValidationError("User must belong to a company")

        # Add the company and created_by to the validated data
        validated_data["company"] = company
        validated_data["created_by"] = self.context["request"].user

        return super().create(validated_data)


class ManufacturingDataSerializer(serializers.ModelSerializer):
    """Serializer for the ManufacturingData model"""

    class Meta:
        model = ManufacturingData
        fields = [
            "id",
            "self_assessment",
            "created_at",
            "updated_at",
            "product_type",
            "annual_production",
            "production_unit",
            "electricity_consumption",
            "electricity_renewable_percentage",
            "fuel_consumption",
            "fuel_type",
            "water_consumption",
            "waste_production",
            "recycled_waste_percentage",
            "is_complete",
        ]
        read_only_fields = ["created_at", "updated_at"]


class SupplierDataSerializer(serializers.ModelSerializer):
    """Serializer for the SupplierData model"""

    class Meta:
        model = SupplierData
        fields = [
            "id",
            "supply_chain",
            "created_at",
            "updated_at",
            "name",
            "component",
            "shares_co2_data",
            "data_format",
            "carbon_footprint",
            "carbon_footprint_unit",
            "use_estimates",
        ]
        read_only_fields = ["created_at", "updated_at"]


class SupplyChainSerializer(serializers.ModelSerializer):
    """Serializer for the SupplyChain model"""

    suppliers = SupplierDataSerializer(many=True, read_only=True)

    class Meta:
        model = SupplyChain
        fields = [
            "id",
            "self_assessment",
            "created_at",
            "updated_at",
            "has_suppliers",
            "is_complete",
            "suppliers",
        ]
        read_only_fields = ["created_at", "updated_at", "suppliers"]


class ReductionRecommendationSerializer(serializers.ModelSerializer):
    """Serializer for the ReductionRecommendation model"""

    class Meta:
        model = ReductionRecommendation
        fields = [
            "id",
            "carbon_footprint_result",
            "created_at",
            "title",
            "description",
            "potential_reduction",
        ]
        read_only_fields = ["created_at"]


class CarbonFootprintResultSerializer(serializers.ModelSerializer):
    """Serializer for the CarbonFootprintResult model"""

    recommendations = ReductionRecommendationSerializer(many=True, read_only=True)

    class Meta:
        model = CarbonFootprintResult
        fields = [
            "id",
            "self_assessment",
            "created_at",
            "updated_at",
            "total_carbon_footprint",
            "carbon_intensity",
            "circularity_index",
            "direct_operations_emissions",
            "purchased_electricity_emissions",
            "supply_chain_emissions",
            "dpp_generated",
            "dpp_file_path",
            "recommendations",
        ]
        read_only_fields = ["created_at", "updated_at", "recommendations"]


class CompleteAssessmentSerializer(serializers.Serializer):
    """
    A serializer that combines all assessment data for a comprehensive view
    or for submitting a complete assessment in one request.
    """

    self_assessment = SelfAssessmentSerializer()
    manufacturing_data = serializers.DictField()
    supply_chain = serializers.DictField()
    suppliers = serializers.ListField(child=serializers.DictField(), required=False)

    def create(self, validated_data):
        # Get request from context
        request = self.context.get("request")
        if not request or not request.user:
            raise serializers.ValidationError("Authentication required")

        # Get company from user
        company = request.user.companies.first()
        if not company:
            raise serializers.ValidationError("User must belong to a company")

        # First create the self assessment
        self_assessment_data = validated_data.pop("self_assessment")
        self_assessment_data["company"] = company
        self_assessment_data["created_by"] = request.user
        self_assessment = SelfAssessment.objects.create(**self_assessment_data)

        # Then create the manufacturing data
        manufacturing_data = validated_data.pop("manufacturing_data")
        manufacturing_data["self_assessment"] = self_assessment
        manufacturing = ManufacturingData.objects.create(**manufacturing_data)

        # Then create the supply chain
        supply_chain_data = validated_data.pop("supply_chain")
        supply_chain_data["self_assessment"] = self_assessment
        supply_chain = SupplyChain.objects.create(**supply_chain_data)

        # Finally, create any suppliers
        suppliers = []
        suppliers_data = validated_data.pop("suppliers", [])
        for supplier_data in suppliers_data:
            supplier_data["supply_chain"] = supply_chain
            supplier = SupplierData.objects.create(**supplier_data)
            suppliers.append(supplier)

        return {
            "self_assessment": self_assessment,
            "manufacturing_data": manufacturing,
            "supply_chain": supply_chain,
            "suppliers": suppliers,
        }
