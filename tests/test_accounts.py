import pytest

from .conftest import UserFactory


@pytest.mark.django_db
def test_register_success(api_client):
    data = {
        "email": "test@test.com",
        "full_name": "علی محمدی",
        "password": "testpass123",
        "password2": "testpass123",
    }
    response = api_client.post("/api/auth/register/", data=data)
    assert response.status_code == 201
    assert response.data["email"] == "test@test.com"

@pytest.mark.django_db
def test_register_invalid_email(api_client):
    data = {
        "email": "test@test",
        "full_name": "علی محمدی",
        "password": "testpass123",
        "password2": "testpass123",
    
    }
    response = api_client.post("/api/auth/register/", data=data)
    assert response.status_code == 400


@pytest.mark.django_db
def test_register_duplicate_email(api_client, user):
    data = {
        "email": user.email,
        "full_name": "کاربر دوم",
        "password": "testpass123",
        "password2": "testpass123",
    }
    response = api_client.post("/api/auth/register/", data=data)
    assert response.status_code == 400


@pytest.mark.django_db
def test_register_password_mismatch(api_client):
    data = {
        "email": "test@test.com",
        "full_name": "علی محمدی",
        "password": "testpass123",
        "password2": "wrongpassword",
    }
    response = api_client.post("/api/auth/register/", data=data)
    assert response.status_code == 400
    assert "password" in response.data


@pytest.mark.django_db
def test_login_success(api_client, user):
    data = {
        "email": user.email,
        "password": "testpass123",
    }
    response = api_client.post("/api/auth/login/", data=data)
    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_login_wrong_password(api_client, user):
    data = {
        "email": user.email,
        "password": "wrongpassword",
    }
    response = api_client.post("/api/auth/login/", data=data)
    assert response.status_code == 401


@pytest.mark.django_db
def test_profile_get(authenticated_client, user):
    response = authenticated_client.get("/api/auth/profile/")
    assert response.status_code == 200
    assert response.data["email"] == user.email
    assert response.data["full_name"] == user.full_name


@pytest.mark.django_db
def test_profile_unauthorized(api_client):
    response = api_client.get("/api/auth/profile/")
    assert response.status_code == 401


@pytest.mark.django_db
def test_profile_update(authenticated_client):
    data = {"full_name": "اسم جدید"}
    response = authenticated_client.patch("/api/auth/profile/", data=data)
    assert response.status_code == 200
    assert response.data["full_name"] == "اسم جدید"


@pytest.mark.django_db
def test_logout_success(authenticated_client, user):
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)

    response = authenticated_client.post(
        "/api/auth/logout/",
        data={"refresh": str(refresh)},
    )
    assert response.status_code == 205


@pytest.mark.django_db
def test_change_password_success(authenticated_client):
    data = {
        "old_password": "testpass123",
        "new_password": "newpass123",
        "new_password2": "newpass123",
    }
    response = authenticated_client.post("/api/auth/change-password/", data=data)
    assert response.status_code == 200


@pytest.mark.django_db
def test_change_password_wrong_old(authenticated_client):
    data = {
        "old_password": "wrongpass",
        "new_password": "newpass123",
        "new_password2": "newpass123",
    }
    response = authenticated_client.post("/api/auth/change-password/", data=data)
    assert response.status_code == 400


