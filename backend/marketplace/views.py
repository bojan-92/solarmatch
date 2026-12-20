from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Role
from accounts.permissions import IsHomeowner, IsInstaller

from . import services
from .models import Project, ProjectStatus, Quote, QuoteStatus, RoofType
from .pagination import StandardPagination
from .serializers import (
    AcceptQuoteSerializer,
    HomeownerQuoteSerializer,
    InstallerProjectSerializer,
    InstallerProjectWithAddressSerializer,
    InstallerQuoteSerializer,
    ProjectSerializer,
    QuoteUpdateSerializer,
    QuoteWriteSerializer,
)
from .us_states import USState

QUOTE_SORT_KEYS = {
    "total_price": lambda quote: (quote.total_price, quote.id),
    "price_per_watt": lambda quote: (quote.price_per_watt, quote.id),
    "warranty": lambda quote: (-quote.warranty_years, quote.id),
}


class ProjectListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsHomeowner()]
        return super().get_permissions()

    def get(self, request):
        serializer_class: type[serializers.ModelSerializer]
        if request.user.role == Role.HOMEOWNER:
            projects = Project.objects.filter(homeowner=request.user)
            serializer_class = ProjectSerializer
        else:
            projects = Project.objects.filter(status=ProjectStatus.OPEN)
            state = request.query_params.get("state")
            if state:
                if state not in USState.values:
                    raise ValidationError({"state": f"Unknown state: {state}."})
                projects = projects.filter(state=state)
            serializer_class = InstallerProjectSerializer

        paginator = StandardPagination()
        page = paginator.paginate_queryset(
            projects.order_by("-created_at", "-id"), request, view=self
        )
        return paginator.get_paginated_response(serializer_class(page, many=True).data)

    def post(self, request):
        serializer = ProjectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(homeowner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProjectDetailView(APIView):
    def get(self, request, pk):
        if request.user.role == Role.HOMEOWNER:
            project = get_object_or_404(Project, pk=pk, homeowner=request.user)
            return Response(ProjectSerializer(project).data)

        visible = Project.objects.filter(
            Q(status=ProjectStatus.OPEN) | Q(quotes__installer=request.user)
        ).distinct()
        project = get_object_or_404(visible, pk=pk)
        has_won = project.quotes.filter(
            installer=request.user, status=QuoteStatus.ACCEPTED
        ).exists()
        serializer_class = (
            InstallerProjectWithAddressSerializer if has_won else InstallerProjectSerializer
        )
        return Response(serializer_class(project).data)


class ProjectQuotesView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsInstaller()]
        return [IsHomeowner()]

    def get(self, request, pk):
        project = get_object_or_404(Project, pk=pk, homeowner=request.user)
        sort = request.query_params.get("sort", "total_price")
        if sort not in QUOTE_SORT_KEYS:
            raise ValidationError({"sort": f"Choose one of: {', '.join(QUOTE_SORT_KEYS)}."})

        quotes = project.quotes.exclude(status=QuoteStatus.WITHDRAWN).select_related("installer")
        ordered = sorted(quotes, key=QUOTE_SORT_KEYS[sort])
        return Response(HomeownerQuoteSerializer(ordered, many=True).data)

    def post(self, request, pk):
        serializer = QuoteWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        quote = services.submit_quote(
            project_id=pk, installer=request.user, data=serializer.validated_data
        )
        return Response(InstallerQuoteSerializer(quote).data, status=status.HTTP_201_CREATED)


class InstallerQuoteListView(APIView):
    permission_classes = [IsInstaller]

    def get(self, request):
        quotes = (
            Quote.objects.filter(installer=request.user)
            .select_related("project")
            .order_by("-created_at", "-id")
        )
        paginator = StandardPagination()
        page = paginator.paginate_queryset(quotes, request, view=self)
        return paginator.get_paginated_response(InstallerQuoteSerializer(page, many=True).data)


class InstallerQuoteDetailView(APIView):
    permission_classes = [IsInstaller]

    def get(self, request, pk):
        quote = get_object_or_404(
            Quote.objects.select_related("project"), pk=pk, installer=request.user
        )
        return Response(InstallerQuoteSerializer(quote).data)

    def put(self, request, pk):
        serializer = QuoteUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        changes = dict(serializer.validated_data)
        expected_version = changes.pop("version")
        quote = services.update_quote(
            quote_id=pk,
            installer=request.user,
            expected_version=expected_version,
            changes=changes,
        )
        return Response(InstallerQuoteSerializer(quote).data)


class WithdrawQuoteView(APIView):
    permission_classes = [IsInstaller]

    def post(self, request, pk):
        quote = services.withdraw_quote(quote_id=pk, installer=request.user)
        return Response(InstallerQuoteSerializer(quote).data)


class AcceptQuoteView(APIView):
    permission_classes = [IsHomeowner]

    def post(self, request, pk):
        serializer = AcceptQuoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        quote = services.accept_quote(
            quote_id=pk,
            homeowner=request.user,
            expected_version=serializer.validated_data["version"],
        )
        return Response(HomeownerQuoteSerializer(quote).data)


class ChoicesView(APIView):
    def get(self, request):
        return Response(
            {
                "states": [{"value": v, "label": label} for v, label in USState.choices],
                "roof_types": [{"value": v, "label": label} for v, label in RoofType.choices],
            }
        )
