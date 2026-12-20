from decimal import Decimal

import pytest
from rest_framework.test import APIClient

from accounts.models import Role, User
from marketplace.models import Project, Quote, RoofType


@pytest.fixture
def make_user(db):
    def _make_user(email, role, company_name=""):
        return User.objects.create_user(
            email,
            "SunnyRoof42!",
            role=role,
            first_name="Test",
            last_name="User",
            company_name=company_name,
        )

    return _make_user


@pytest.fixture
def homeowner(make_user):
    return make_user("john.beam@example.com", Role.HOMEOWNER)


@pytest.fixture
def installer(make_user):
    return make_user("sam@sunnysolar.com", Role.INSTALLER, company_name="Sunny Solar")


@pytest.fixture
def make_project(homeowner):
    def _make_project(owner=None, **overrides):
        values = {
            "street_address": "12 Oak Street",
            "zip_code": "94105",
            "state": "CA",
            "monthly_bill": Decimal("180.00"),
            "roof_type": RoofType.ASPHALT_SHINGLE,
        }
        return Project.objects.create(homeowner=owner or homeowner, **{**values, **overrides})

    return _make_project


@pytest.fixture
def project(make_project):
    return make_project()


@pytest.fixture
def make_quote():
    def _make_quote(project, installer, **overrides):
        values = {
            "system_size_kw": Decimal("7.50"),
            "total_price": Decimal("21000.00"),
            "panel_manufacturer": "SunPower",
            "panel_count": 18,
            "warranty_years": 25,
            "annual_production_kwh": 10500,
        }
        return Quote.objects.create(project=project, installer=installer, **{**values, **overrides})

    return _make_quote


@pytest.fixture
def login_as():
    def _login_as(user):
        client = APIClient()
        client.force_login(user)
        return client

    return _login_as
