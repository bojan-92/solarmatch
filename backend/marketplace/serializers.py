from rest_framework import serializers

from .models import Project, Quote, QuoteStatus

INSTALLER_PROJECT_FIELDS = [
    "id",
    "zip_code",
    "state",
    "monthly_bill",
    "roof_type",
    "note",
    "status",
    "created_at",
]

QUOTE_FIELDS = [
    "system_size_kw",
    "total_price",
    "panel_manufacturer",
    "panel_count",
    "warranty_years",
    "annual_production_kwh",
    "message",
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


class QuoteWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quote
        fields = QUOTE_FIELDS


class HomeownerQuoteSerializer(serializers.ModelSerializer):
    installer_company = serializers.CharField(source="installer.company_name", read_only=True)
    price_per_watt = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Quote
        fields = [
            "id",
            "installer_company",
            *QUOTE_FIELDS,
            "price_per_watt",
            "status",
            "version",
            "created_at",
        ]


class InstallerQuoteSerializer(serializers.ModelSerializer):
    price_per_watt = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    project = serializers.SerializerMethodField()

    class Meta:
        model = Quote
        fields = [
            "id",
            "project",
            *QUOTE_FIELDS,
            "price_per_watt",
            "status",
            "version",
            "created_at",
        ]

    def get_project(self, quote):
        if quote.status == QuoteStatus.ACCEPTED:
            return InstallerProjectWithAddressSerializer(quote.project).data
        return InstallerProjectSerializer(quote.project).data


class QuoteUpdateSerializer(QuoteWriteSerializer):
    """edit operation must say which version of the quote it was based on"""

    version = serializers.IntegerField(min_value=1)

    class Meta(QuoteWriteSerializer.Meta):
        fields = [*QUOTE_FIELDS, "version"]


class AcceptQuoteSerializer(serializers.Serializer):
    version = serializers.IntegerField(min_value=1)
