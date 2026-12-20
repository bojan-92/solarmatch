from django.core.management import call_command

from accounts.models import User
from marketplace.models import Project, ProjectStatus, Quote, QuoteStatus


def test_seed_loads_consistent_demo_data_once(db):
    call_command("seed")
    call_command("seed")

    assert User.objects.count() == 4
    closed = Project.objects.get(status=ProjectStatus.CLOSED)
    assert closed.quotes.filter(status=QuoteStatus.ACCEPTED).count() == 1
    assert not Quote.objects.filter(
        project__status=ProjectStatus.CLOSED, status=QuoteStatus.PENDING
    ).exists()
