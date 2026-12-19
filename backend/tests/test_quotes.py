from decimal import Decimal

import pytest

from accounts.models import Role
from marketplace.models import ProjectStatus, Quote

NEW_QUOTE = {
    "system_size_kw": "7.50",
    "total_price": "21000.00",
    "panel_manufacturer": "SunnySolar",
    "panel_count": 18,
    "warranty_years": 25,
    "annual_production_kwh": 10500,
}


def test_installer_submits_quote_with_price_per_watt_from_backend(project, installer, login_as):
    response = login_as(installer).post(
        f"/api/projects/{project.id}/quotes", NEW_QUOTE, format="json"
    )

    assert response.status_code == 201
    assert response.data["price_per_watt"] == "2.80"
    assert response.data["status"] == "pending"
    assert "street_address" not in response.data["project"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("system_size_kw", "0"),
        ("total_price", "-100.00"),
        ("total_price", "21000.005"),
    ],
)
def test_nonsense_quote_values_are_refused_with_clear_error(
    project, installer, login_as, field, value
):
    response = login_as(installer).post(
        f"/api/projects/{project.id}/quotes", {**NEW_QUOTE, field: value}, format="json"
    )

    assert response.status_code == 400
    assert field in response.data
    assert not Quote.objects.exists()


def test_closed_project_takes_no_new_quotes(project, installer, login_as):
    project.status = ProjectStatus.CLOSED
    project.save()

    response = login_as(installer).post(
        f"/api/projects/{project.id}/quotes", NEW_QUOTE, format="json"
    )

    assert response.status_code == 409
    assert not Quote.objects.exists()


@pytest.mark.parametrize(
    ("sort", "expected"),
    [
        ("total_price", ["b", "a", "c"]),
        ("price_per_watt", ["c", "a", "b"]),
        ("warranty", ["a", "c", "b"]),
    ],
)
def test_homeowner_compares_quotes_sorted(
    project, installer, make_quote, login_as, sort, expected
):
    quotes = {
        "a": make_quote(project, installer, total_price=Decimal("21000.00"),
                        system_size_kw=Decimal("7.50"), warranty_years=30),
        "b": make_quote(project, installer, total_price=Decimal("18000.00"),
                        system_size_kw=Decimal("6.00"), warranty_years=10),
        "c": make_quote(project, installer, total_price=Decimal("24000.00"),
                        system_size_kw=Decimal("10.00"), warranty_years=25),
    }

    response = login_as(project.homeowner).get(
        f"/api/projects/{project.id}/quotes", {"sort": sort}
    )

    assert [q["id"] for q in response.data] == [quotes[name].id for name in expected]


def test_quotes_are_visible_only_to_their_owners(
    project, installer, make_user, make_quote, login_as
):
    make_quote(project, installer)
    other_installer = make_user("lee@brightsun.com", Role.INSTALLER, company_name="Bright Sun")
    other_homeowner = make_user("eve@example.com", Role.HOMEOWNER)

    assert login_as(other_installer).get("/api/quotes").data["results"] == []
    assert login_as(other_homeowner).get(f"/api/projects/{project.id}/quotes").status_code == 404