from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import APIException

from .models import Project, ProjectStatus, Quote, QuoteStatus


class Conflict(APIException):
    status_code = 409
    default_detail = "This action conflicts with the current state."
    default_code = "conflict"


@transaction.atomic
def submit_quote(*, project_id, installer, data):
    project = get_object_or_404(Project.objects.select_for_update(), pk=project_id)
    if project.status != ProjectStatus.OPEN:
        raise Conflict("This project is closed and no longer takes quotes.")
    return Quote.objects.create(project=project, installer=installer, **data)


def _lock_pending_quote(*, quote_id, installer, expected_version=None):
    quote = get_object_or_404(Quote, pk=quote_id, installer=installer)
    Project.objects.select_for_update().get(pk=quote.project_id)
    quote.refresh_from_db()
    if quote.status != QuoteStatus.PENDING:
        raise Conflict("Only pending quotes can be changed.")
    if expected_version is not None and quote.version != expected_version:
        raise Conflict("This quote has changed since you loaded it. Reload and try again.")
    return quote


@transaction.atomic
def update_quote(*, quote_id, installer, expected_version, changes):
    quote = _lock_pending_quote(
        quote_id=quote_id, installer=installer, expected_version=expected_version
    )
    for field, value in changes.items():
        setattr(quote, field, value)
    quote.version += 1
    quote.save()
    return quote


@transaction.atomic
def withdraw_quote(*, quote_id, installer):
    quote = _lock_pending_quote(quote_id=quote_id, installer=installer)
    quote.status = QuoteStatus.WITHDRAWN
    quote.version += 1
    quote.save()
    return quote


@transaction.atomic
def accept_quote(*, quote_id, homeowner, expected_version):
    quote = get_object_or_404(Quote, pk=quote_id, project__homeowner=homeowner)
    project = Project.objects.select_for_update().get(pk=quote.project_id)
    quote.refresh_from_db()

    if project.status != ProjectStatus.OPEN:
        raise Conflict("This project is already closed.")
    if quote.status != QuoteStatus.PENDING:
        raise Conflict("Only pending quotes can be accepted.")
    if quote.version != expected_version:
        raise Conflict("This quote has changed since you loaded it. Review it and try again.")

    project.quotes.filter(status=QuoteStatus.PENDING).exclude(pk=quote.pk).update(
        status=QuoteStatus.DECLINED, version=F("version") + 1
    )
    quote.status = QuoteStatus.ACCEPTED
    quote.version += 1
    quote.save(update_fields=["status", "version"])
    project.status = ProjectStatus.CLOSED
    project.save(update_fields=["status"])
    return quote
