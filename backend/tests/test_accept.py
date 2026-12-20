from accounts.models import Role
from marketplace.models import ProjectStatus, Quote, QuoteStatus


def accept(client, quote, version=1):
    return client.post(f"/api/quotes/{quote.id}/accept", {"version": version}, format="json")


def test_accepting_closes_project_and_declines_every_other_pending_quote(
    project, installer, make_user, make_quote, login_as
):
    rival = make_user("mark.bee@brightsun.com", Role.INSTALLER, company_name="Bright Sun")
    chosen = make_quote(project, installer)
    alternative = make_quote(project, installer)
    rivals_quote = make_quote(project, rival)
    withdrawn = make_quote(project, rival, status=QuoteStatus.WITHDRAWN)

    response = accept(login_as(project.homeowner), chosen)

    assert response.status_code == 200
    assert dict(Quote.objects.values_list("id", "status")) == {
        chosen.id: QuoteStatus.ACCEPTED,
        alternative.id: QuoteStatus.DECLINED,
        rivals_quote.id: QuoteStatus.DECLINED,
        withdrawn.id: QuoteStatus.WITHDRAWN,
    }
    project.refresh_from_db()
    assert project.status == ProjectStatus.CLOSED


def test_only_the_winner_sees_the_street_after_acceptance(
    project, installer, make_user, make_quote, login_as
):
    rival = make_user("mark.bee@brightsun.com", Role.INSTALLER, company_name="Bright Sun")
    chosen = make_quote(project, installer)
    make_quote(project, rival)

    accept(login_as(project.homeowner), chosen)

    street = project.street_address
    assert street in login_as(installer).get("/api/quotes").content.decode()
    assert street not in login_as(rival).get("/api/quotes").content.decode()


def test_accept_based_on_stale_version_changes_nothing(project, installer, make_quote, login_as):
    quote = make_quote(project, installer, version=2)

    response = accept(login_as(project.homeowner), quote, version=1)

    assert response.status_code == 409
    quote.refresh_from_db()
    project.refresh_from_db()
    assert quote.status == QuoteStatus.PENDING
    assert project.status == ProjectStatus.OPEN


def test_only_the_projects_homeowner_can_accept(
    project, installer, make_user, make_quote, login_as
):
    quote = make_quote(project, installer)
    stranger = make_user("mark.bee@example.com", Role.HOMEOWNER)

    assert accept(login_as(stranger), quote).status_code == 404
    assert accept(login_as(installer), quote).status_code == 403
    quote.refresh_from_db()
    assert quote.status == QuoteStatus.PENDING
