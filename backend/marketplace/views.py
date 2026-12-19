from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Role
from accounts.permissions import IsHomeowner

from .models import Project, ProjectStatus, QuoteStatus
from .serializers import (
    InstallerProjectSerializer,
    ProjectSerializer,
    InstallerProjectWithAddressSerializer,
)
from .us_states import USState
from .pagination import StandardPagination


class ProjectListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [IsHomeowner()]
        return super().get_permissions()

    def get(self, request):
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
