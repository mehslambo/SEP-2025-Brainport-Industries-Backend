from django.contrib.auth import get_user_model
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from core import serializers
from core.models import Company, CompanyMembership
from core.permissions import IsCompanyMemberOrReadOnly
from core.serializers import CompanySerializer
from core.serializers.user_serializer import UserUsernameSerializer

User = get_user_model()

class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy', 'add_user', 'remove_user']:
            return [permissions.IsAuthenticated(), IsCompanyMemberOrReadOnly()]
        return [permissions.IsAuthenticated()]

    def get_serializer(self, *args, **kwargs):
        serializer = super().get_serializer(*args, **kwargs)
        if self.action == "retrieve" and "pk" in self.kwargs:
            # The "pk" check above helps prevent the get_object() below from failing
            company = self.get_object()
            # Suppress the users field if the user is not a member of the company
            if not company.user_has_permission(self.request.user):
                serializer.fields.pop("users", None)
        return serializer

    def get_serializer_class(self):
        if self.action in ["add_user", "remove_user"]:
            return UserUsernameSerializer
        return super().get_serializer_class()

    @action(detail=True, methods=["post"])
    def add_user(self, request, pk=None):
        company = self.get_object()
        try:
            user = User.objects.get(username=request.data.get("username"))
        except User.DoesNotExist:
            return Response({"detail": "User not found"}, status=404)
        CompanyMembership.objects.get_or_create(user=user, company=company)
        return Response({"status": "User added"})

    @action(detail=True, methods=["post"])
    def remove_user(self, request, pk=None):
        company = self.get_object()
        try:
            user = User.objects.get(username=request.data.get("username"))
        except User.DoesNotExist:
            return Response({"detail": "User not found"}, status=404)
        try:
            membership = CompanyMembership.objects.get(user=user, company=company)
            membership.delete()
        except CompanyMembership.DoesNotExist:
            return Response({"detail": "Membership not found"}, status=404)
        return Response({"status": "User removed"})