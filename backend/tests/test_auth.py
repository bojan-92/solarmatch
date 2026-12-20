import pytest
from django.db import IntegrityError
from rest_framework.test import APIClient

from accounts.models import Role, User

pytestmark = pytest.mark.django_db

HOMEOWNER = {
    "email": "john.beam@example.com",
    "password": "SunnyRoof42!",
    "password_confirm": "SunnyRoof42!",
    "first_name": "John",
    "last_name": "Beam",
    "role": "homeowner",
}


def test_register_hashes_password_and_logs_user_in():
    client = APIClient()

    response = client.post("/api/auth/register", HOMEOWNER, format="json")

    assert response.status_code == 201
    assert "password" not in response.data
    user = User.objects.get()
    assert user.password.startswith("argon2$argon2id$")
    assert user.check_password(HOMEOWNER["password"])
    assert client.get("/api/auth/me").data["user"]["email"] == "john.beam@example.com"


def test_same_email_in_different_case_is_rejected():
    APIClient().post("/api/auth/register", HOMEOWNER, format="json")

    response = APIClient().post(
        "/api/auth/register", {**HOMEOWNER, "email": "JoHN.BeAm@example.com"}, format="json"
    )

    assert response.status_code == 400
    assert "email" in response.data
    assert User.objects.count() == 1


def test_installer_can_register_with_company():
    response = APIClient().post(
        "/api/auth/register",
        {**HOMEOWNER, "role": "installer", "company_name": "Sunny Solar"},
        format="json",
    )

    assert response.status_code == 201
    user = User.objects.get()
    assert user.role == Role.INSTALLER
    assert user.company_name == "Sunny Solar"


def test_installer_without_company_is_rejected_by_api_and_database():
    response = APIClient().post(
        "/api/auth/register", {**HOMEOWNER, "role": "installer"}, format="json"
    )
    assert response.status_code == 400
    assert "company_name" in response.data

    with pytest.raises(IntegrityError, match="user_company_name_matches_role"):
        User.objects.create_user("bob@example.com", "Sunny-Roof-42!", role=Role.INSTALLER)


def test_login_without_csrf_token_is_refused():
    client = APIClient(enforce_csrf_checks=True)

    response = client.post(
        "/api/auth/login",
        {"email": "john.beam@example.com", "password": "SunnyRoof42!"},
        format="json",
    )

    assert response.status_code == 403


def test_old_session_cookie_stops_working_after_logout():
    client = APIClient()
    client.post("/api/auth/register", HOMEOWNER, format="json")
    old_session = client.cookies["sessionid"].value

    client.post("/api/auth/logout")
    client.cookies["sessionid"] = old_session

    assert client.get("/api/auth/me").data == {"user": None}


def test_register_rejects_too_short_password():
    response = APIClient().post(
        "/api/auth/register", {**HOMEOWNER, "password": "Xq7!z"}, format="json"
    )

    assert response.status_code == 400
    assert [error.code for error in response.data["password"]] == ["password_too_short"]
    assert User.objects.count() == 0


def test_register_rejects_mismatched_password_confirmation():
    response = APIClient().post(
        "/api/auth/register", {**HOMEOWNER, "password_confirm": "SunnyRoof42?"}, format="json"
    )

    assert response.status_code == 400
    assert "password_confirm" in response.data
    assert User.objects.count() == 0
