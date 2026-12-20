from accounts.models import Role
from marketplace.models import Project, ProjectStatus, QuoteStatus

NEW_PROJECT = {
    "street_address": "7 Elm Road",
    "zip_code": "02139",
    "state": "MA",
    "monthly_bill": "145.50",
    "roof_type": "metal",
}


def test_homeowner_creates_project_for_themselves_only(homeowner, make_user, login_as):
    other = make_user("anna@example.com", Role.HOMEOWNER)

    response = login_as(homeowner).post(
        "/api/projects",
        {**NEW_PROJECT, "homeowner": other.id, "status": "closed"},
        format="json",
    )

    assert response.status_code == 201
    project = Project.objects.get()
    assert project.homeowner == homeowner
    assert project.status == ProjectStatus.OPEN


def test_installer_cannot_create_project(installer, login_as):
    response = login_as(installer).post("/api/projects", NEW_PROJECT, format="json")

    assert response.status_code == 403
    assert not Project.objects.exists()


def test_homeowner_sees_only_own_projects(project, make_user, login_as):
    other = login_as(make_user("john@example.com", Role.HOMEOWNER))

    assert other.get("/api/projects").data["results"] == []
    assert other.get(f"/api/projects/{project.id}").status_code == 404


def test_street_address_is_shown_only_to_the_winning_installer(
        project, installer, make_user, make_quote, login_as
):
    street = project.street_address
    loser_installer = make_user("john@sunny.com", Role.INSTALLER, company_name="Sunny Day")
    make_quote(project, loser_installer)

    for user in (installer, loser_installer):
        client = login_as(user)
        assert street not in client.get("/api/projects").content.decode()
        assert street not in client.get(f"/api/projects/{project.id}").content.decode()

    make_quote(project, installer, status=QuoteStatus.ACCEPTED)
    project.status = ProjectStatus.CLOSED
    project.save()

    assert login_as(installer).get(f"/api/projects/{project.id}").data["street_address"] == street
    assert (
            street not in login_as(loser_installer).get(f"/api/projects/{project.id}").content.decode()
    )


def test_installer_browses_only_open_projects_in_chosen_state(installer, make_project, login_as):
    open_in_ca = make_project(state="CA")
    make_project(state="TX")
    make_project(state="CA", status=ProjectStatus.CLOSED)

    response = login_as(installer).get("/api/projects", {"state": "CA"})

    assert [p["id"] for p in response.data["results"]] == [open_in_ca.id]


def test_project_list_is_paginated_newest_first(installer, make_project, login_as):
    newest_first = [make_project().id for _ in range(3)][::-1]
    client = login_as(installer)

    first = client.get("/api/projects", {"page_size": 2}).data
    second = client.get("/api/projects", {"page_size": 2, "page": 2}).data

    assert first["count"] == 3
    assert [p["id"] for p in first["results"] + second["results"]] == newest_first
    assert second["next"] is None


def test_choices_list_states_and_roof_types(homeowner, login_as):
    data = login_as(homeowner).get("/api/choices").data

    assert {"value": "CA", "label": "California"} in data["states"]
    assert [r["value"] for r in data["roof_types"]] == ["asphalt_shingle", "metal", "tile", "flat"]
