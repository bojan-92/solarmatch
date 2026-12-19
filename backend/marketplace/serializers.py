from rest_framework import serializers

from .models import Project

INSTALLER_PROJECT_FIELDS = [
    "id", "zip_code", "state", "monthly_bill", "roof_type", "note", "status", "created_at",
]


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["street_address", *INSTALLER_PROJECT_FIELDS]
        read_only_fields = ["id", "status", "created_at"]


class InstallerProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = INSTALLER_PROJECT_FIELDS


class InstallerProjectWithAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["street_address", *INSTALLER_PROJECT_FIELDS]