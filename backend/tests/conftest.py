from decimal import Decimal

import pytest

from accounts.models import Role, User
from marketplace.models import Project, RoofType


@pytest.fixture
def homeowner(db):
    return User.objects.create_user(
        "john@example.com", "SunnyRoof42!", role=Role.HOMEOWNER,
        first_name="John", last_name="Beam",
    )


@pytest.fixture
def installer(db):
    return User.objects.create_user(
        "sam@sunnysolar.com", "SunnyRoof42!", role=Role.INSTALLER,
        first_name="Sam", last_name="Reed", company_name="Sunny Solar",
    )


@pytest.fixture
def project(homeowner):
    return Project.objects.create(
        homeowner=homeowner,
        street_address="12 Oak Street",
        zip_code="94105",
        state="CA",
        monthly_bill=Decimal("180.00"),
        roof_type=RoofType.ASPHALT_SHINGLE,
    )
