from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import APIException

from .models import Project, ProjectStatus, Quote


class Conflict(APIException):
    status_code = 409
    default_detail = "This action conflicts with the current state."
    default_code = "conflict"


@transaction.atomic
def submit_quote(project_id, installer, data):
    project = get_object_or_404(Project.objects.select_for_update(), pk=project_id)
    if project.status != ProjectStatus.OPEN:
        raise Conflict("This project is closed and no longer takes quotes.")
    return Quote.objects.create(project=project, installer=installer, **data)