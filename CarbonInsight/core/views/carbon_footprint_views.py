from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from core.models.carbon_footprint import (
    SelfAssessment,
    ManufacturingData,
    SupplyChain,
    SupplierData,
    CarbonFootprintResult,
    ReductionRecommendation,
)
from core.serializers.carbon_footprint_serializers import (
    SelfAssessmentSerializer,
    ManufacturingDataSerializer,
    SupplyChainSerializer,
    SupplierDataSerializer,
    CarbonFootprintResultSerializer,
    ReductionRecommendationSerializer,
    CompleteAssessmentSerializer,
)
from core.services.carbon_footprint_calculator import CarbonFootprintCalculator


class SelfAssessmentViewSet(viewsets.ModelViewSet):
    """ViewSet for the SelfAssessment model"""

    serializer_class = SelfAssessmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Filter queryset to only show self-assessments for the user's companies"""
        user = self.request.user
        return SelfAssessment.objects.filter(company__in=user.companies.all())

    def get_serializer_context(self):
        """Pass the request to the serializer for access to the user"""
        context = super().get_serializer_context()
        return context


class ManufacturingDataViewSet(viewsets.ModelViewSet):
    """ViewSet for the ManufacturingData model"""

    serializer_class = ManufacturingDataSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Filter queryset to only show manufacturing data for the user's assessments"""
        user = self.request.user
        return ManufacturingData.objects.filter(
            self_assessment__company__in=user.companies.all()
        )


class SupplyChainViewSet(viewsets.ModelViewSet):
    """ViewSet for the SupplyChain model"""

    serializer_class = SupplyChainSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Filter queryset to only show supply chains for the user's assessments"""
        user = self.request.user
        return SupplyChain.objects.filter(
            self_assessment__company__in=user.companies.all()
        )


class SupplierDataViewSet(viewsets.ModelViewSet):
    """ViewSet for the SupplierData model"""

    serializer_class = SupplierDataSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Filter queryset to only show supplier data for the user's supply chains"""
        user = self.request.user
        return SupplierData.objects.filter(
            supply_chain__self_assessment__company__in=user.companies.all()
        )


class CarbonFootprintResultViewSet(viewsets.ModelViewSet):
    """ViewSet for the CarbonFootprintResult model"""

    serializer_class = CarbonFootprintResultSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Filter queryset to only show results for the user's assessments"""
        user = self.request.user
        return CarbonFootprintResult.objects.filter(
            self_assessment__company__in=user.companies.all()
        )

    @action(detail=False, methods=["post"])
    def calculate(self, request):
        """
        Calculate the carbon footprint for a given self-assessment
        Expects assessment_id in the request data
        """
        assessment_id = request.data.get("assessment_id")
        if not assessment_id:
            return Response(
                {"detail": "assessment_id is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Verify the user has access to this assessment
        try:
            assessment = SelfAssessment.objects.get(
                id=assessment_id, company__in=request.user.companies.all()
            )
        except SelfAssessment.DoesNotExist:
            return Response(
                {"detail": "Assessment not found or access denied"},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            # Run the calculation
            calculator = CarbonFootprintCalculator(assessment_id)
            result = calculator.calculate()

            # Return the serialized result
            return Response(self.get_serializer(result).data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"detail": f"Calculation error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=False, methods=["post"])
    def generate_dpp(self, request):
        """
        Generate a Digital Product Passport for a given self-assessment
        Expects assessment_id in the request data
        """
        assessment_id = request.data.get("assessment_id")
        if not assessment_id:
            return Response(
                {"detail": "assessment_id is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Verify the user has access to this assessment
        try:
            assessment = SelfAssessment.objects.get(
                id=assessment_id, company__in=request.user.companies.all()
            )
        except SelfAssessment.DoesNotExist:
            return Response(
                {"detail": "Assessment not found or access denied"},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            # Generate the DPP
            calculator = CarbonFootprintCalculator(assessment_id)
            result = calculator.generate_dpp()

            # Return the serialized result
            return Response(
                {
                    "detail": "DPP generated successfully",
                    "result": self.get_serializer(result).data,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            return Response(
                {"detail": f"DPP generation error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=True, methods=["get"])
    def download_dpp(self, request, pk=None):
        """
        Endpoint to download the Digital Product Passport
        in AAS format (.aasx)
        """
        result = self.get_object()
        if not result.dpp_generated or not result.dpp_file_path:
            return Response(
                {"detail": "Digital Product Passport not yet generated"},
                status=status.HTTP_404_NOT_FOUND,
            )

        # In the real implementation, this would serve the file
        # For now, we just return a placeholder response
        return Response({"detail": "DPP download functionality to be implemented"})


class CompleteAssessmentViewSet(viewsets.ViewSet):
    """
    ViewSet for submitting or retrieving a complete assessment
    with all related data in a single request
    """

    permission_classes = [IsAuthenticated]

    def create(self, request):
        """Submit a complete assessment"""
        serializer = CompleteAssessmentSerializer(
            data=request.data, context={"request": request}
        )

        if serializer.is_valid():
            assessment_data = serializer.save()

            response_data = {
                "self_assessment": SelfAssessmentSerializer(
                    assessment_data["self_assessment"]
                ).data,
                "manufacturing_data": ManufacturingDataSerializer(
                    assessment_data["manufacturing_data"]
                ).data,
                "supply_chain": SupplyChainSerializer(
                    assessment_data["supply_chain"]
                ).data,
                "suppliers": SupplierDataSerializer(
                    assessment_data["suppliers"], many=True
                ).data,
            }

            return Response(response_data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def list(self, request):
        """
        List all complete assessments for the user's companies
        Returns a list of self-assessments with their related data nested
        """
        user = request.user
        assessments = SelfAssessment.objects.filter(company__in=user.companies.all())

        # Convert to a list of complete assessment data
        result = []
        for assessment in assessments:
            try:
                manufacturing_data = assessment.manufacturing_data
            except ManufacturingData.DoesNotExist:
                manufacturing_data = None

            try:
                supply_chain = assessment.supply_chain
                suppliers = supply_chain.suppliers.all() if supply_chain else []
            except SupplyChain.DoesNotExist:
                supply_chain = None
                suppliers = []

            result.append(
                {
                    "self_assessment": SelfAssessmentSerializer(assessment).data,
                    "manufacturing_data": (
                        ManufacturingDataSerializer(manufacturing_data).data
                        if manufacturing_data
                        else None
                    ),
                    "supply_chain": (
                        SupplyChainSerializer(supply_chain).data
                        if supply_chain
                        else None
                    ),
                    "suppliers": SupplierDataSerializer(suppliers, many=True).data,
                }
            )

        return Response(result)

    def retrieve(self, request, pk=None):
        """
        Retrieve a complete assessment by self-assessment ID
        Returns the self-assessment with its related data nested
        """
        user = request.user
        try:
            assessment = SelfAssessment.objects.get(
                pk=pk, company__in=user.companies.all()
            )
        except SelfAssessment.DoesNotExist:
            return Response(
                {"detail": "Assessment not found"}, status=status.HTTP_404_NOT_FOUND
            )

        try:
            manufacturing_data = assessment.manufacturing_data
        except ManufacturingData.DoesNotExist:
            manufacturing_data = None

        try:
            supply_chain = assessment.supply_chain
            suppliers = supply_chain.suppliers.all() if supply_chain else []
        except SupplyChain.DoesNotExist:
            supply_chain = None
            suppliers = []

        result = {
            "self_assessment": SelfAssessmentSerializer(assessment).data,
            "manufacturing_data": (
                ManufacturingDataSerializer(manufacturing_data).data
                if manufacturing_data
                else None
            ),
            "supply_chain": (
                SupplyChainSerializer(supply_chain).data if supply_chain else None
            ),
            "suppliers": SupplierDataSerializer(suppliers, many=True).data,
        }

        return Response(result)
