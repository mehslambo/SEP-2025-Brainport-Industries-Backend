from rest_framework import viewsets
from auditlog.models import LogEntry
from rest_framework.permissions import IsAuthenticated

from core.serializers.audit_log_entry_serializer import AuditLogEntrySerializer
from core.filters import AuditLogFilter
from django_filters.rest_framework import DjangoFilterBackend

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Exposes: GET /api/audit/
             GET /api/audit/?content_type=app_label.model&object_pk=<pk>
    """
    queryset = LogEntry.objects.all().order_by("-timestamp")
    serializer_class = AuditLogEntrySerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [DjangoFilterBackend]
    filterset_class = AuditLogFilter