import threading

import pytest
from django.db import connection

from accounts.models import Role
from marketplace.models import ProjectStatus, Quote, QuoteStatus

NEW_QUOTE = {
    "system_size_kw": "7.50",
    "total_price": "21000.00",
    "panel_manufacturer": "SunPower",
    "panel_count": 18,
    "warranty_years": 25,
    "annual_production_kwh": 10500,
}


def run_at_the_same_time(*actions):
    barrier = threading.Barrier(len(actions))
    results = [None] * len(actions)
    errors = []

    def run(index, action):
        try:
            barrier.wait()
            results[index] = action()
        except Exception as exc:
            errors.append(exc)
        finally:
            connection.close()

    threads = [threading.Thread(target=run, args=(i, a)) for i, a in enumerate(actions)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    if errors:
        raise errors[0]
    return results


@pytest.mark.django_db(transaction=True)
def test_two_simultaneous_accepts_produce_exactly_one_winner(
        project, installer, make_user, make_quote, login_as
):
    rival = make_user("mark.bee@brightsun.com", Role.INSTALLER, company_name="Bright Sun")
    first = make_quote(project, installer)
    second = make_quote(project, rival)
    client_a = login_as(project.homeowner)
    client_b = login_as(project.homeowner)

    responses = run_at_the_same_time(
        lambda: client_a.post(f"/api/quotes/{first.id}/accept", {"version": 1}, format="json"),
        lambda: client_b.post(f"/api/quotes/{second.id}/accept", {"version": 1}, format="json"),
    )

    assert sorted(r.status_code for r in responses) == [200, 409]
    assert Quote.objects.filter(status=QuoteStatus.ACCEPTED).count() == 1
    assert not Quote.objects.filter(status=QuoteStatus.PENDING).exists()
    project.refresh_from_db()
    assert project.status == ProjectStatus.CLOSED


@pytest.mark.django_db(transaction=True)
def test_quote_submitted_during_acceptance_is_never_left_pending(
        project, installer, make_user, make_quote, login_as
):
    rival = make_user("mark.bee@brightsun.com", Role.INSTALLER, company_name="Bright Sun")
    chosen = make_quote(project, installer)
    homeowner_client = login_as(project.homeowner)
    rival_client = login_as(rival)

    accepted, submitted = run_at_the_same_time(
        lambda: homeowner_client.post(
            f"/api/quotes/{chosen.id}/accept", {"version": 1}, format="json"
        ),
        lambda: rival_client.post(f"/api/projects/{project.id}/quotes", NEW_QUOTE, format="json"),
    )

    assert accepted.status_code == 200
    assert submitted.status_code in (201, 409)
    assert not Quote.objects.filter(status=QuoteStatus.PENDING).exists()
