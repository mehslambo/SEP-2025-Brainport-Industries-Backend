from rest_framework_dataclasses.serializers import DataclassSerializer

from core.models.emission_trace import EmissionTrace


class EmissionTraceSerializer(DataclassSerializer):
    class Meta:
        dataclass = EmissionTrace