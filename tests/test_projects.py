import pytest
from .factories import ProjectFactory


@pytest.mark.django_db
def test_list_projects(authenticated_client, user, another_user):
    ProjectFactory(owner=user)
    ProjectFactory(owner=user)
    ProjectFactory(owner=another_user)
    response = authenticated_client.get("/api/projects/")
    assert response.status_code == 200
    assert len(response.data) == 2


@pytest.mark.django_db
def test_create_project(authenticated_client):
    data = {
        "name": "پروژه تستی",
        "description": "توضیحات تستی",
    }
    response = authenticated_client.post("/api/projects/", data=data)
    assert response.status_code == 201
    assert response.data["name"] == "پروژه تستی"


@pytest.mark.django_db
def test_create_duplicate_project(authenticated_client, project):
    data = {
        "name": project.name,
        "description": "توضیحات",
    }
    response = authenticated_client.post("/api/projects/", data=data)
    assert response.status_code == 400


@pytest.mark.django_db
def test_get_project(authenticated_client, project):
    response = authenticated_client.get(f"/api/projects/{project.id}/")
    assert response.status_code == 200
    assert response.data["name"] == project.name


@pytest.mark.django_db
def test_get_other_user_project(authenticated_client, another_project):
    response = authenticated_client.get(f"/api/projects/{another_project.id}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_update_project(authenticated_client, project):
    data = {"name": "اسم جدید"}
    response = authenticated_client.patch(
        f"/api/projects/{project.id}/",
        data=data,
    )
    assert response.status_code == 200
    assert response.data["name"] == "اسم جدید"


@pytest.mark.django_db
def test_update_other_user_project(another_authenticated_client, project):
    data = {"name": "اسم جدید"}
    response = another_authenticated_client.patch(
        f"/api/projects/{project.id}/",
        data=data,
    )
    assert response.status_code == 404


@pytest.mark.django_db
def test_delete_project(authenticated_client, project):
    response = authenticated_client.delete(f"/api/projects/{project.id}/")
    assert response.status_code == 204


@pytest.mark.django_db
def test_delete_other_user_project(another_authenticated_client, project):
    response = another_authenticated_client.delete(f"/api/projects/{project.id}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_toggle_active(authenticated_client, project):
    old_status = project.is_active
    response = authenticated_client.post(
        f"/api/projects/{project.id}/toggle-active/",
    )
    assert response.status_code == 200
    assert response.data["is_active"] != old_status


@pytest.mark.django_db
def test_archived_projects(authenticated_client, user):
    ProjectFactory(owner=user, is_active=True)
    ProjectFactory(owner=user, is_active=True)
    ProjectFactory(owner=user, is_active=False)

    response = authenticated_client.get("/api/projects/archived/")
    assert response.status_code == 200
    assert len(response.data) == 1


@pytest.mark.django_db
def test_unauthenticated_cannot_list_projects(api_client):
    response = api_client.get("/api/projects/")
    assert response.status_code == 401
