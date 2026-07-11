import pytest

from .factories import ProjectFactory, TaskFactory


@pytest.mark.django_db
def test_list_tasks(authenticated_client, user, another_user):
    project1 = ProjectFactory(owner=user)
    project2 = ProjectFactory(owner=another_user)
    TaskFactory(project=project1)
    TaskFactory(project=project1)
    TaskFactory(project=project2)
    response = authenticated_client.get("/api/tasks/")
    assert response.status_code == 200
    assert len(response.data) == 2


@pytest.mark.django_db
def test_filter_tasks_by_project(authenticated_client, user):
    project1 = ProjectFactory(owner=user)
    project2 = ProjectFactory(owner=user)
    TaskFactory(project=project1)
    TaskFactory(project=project1)
    TaskFactory(project=project2)
    response = authenticated_client.get("/api/tasks/", {"project": project1.id})
    assert len(response.data) == 2


@pytest.mark.django_db
def test_filter_tasks_by_priority(authenticated_client, user):
    project = ProjectFactory(owner=user)
    TaskFactory(project=project, priority="high")
    TaskFactory(project=project, priority="high")
    TaskFactory(project=project, priority="low")

    response = authenticated_client.get(
        "/api/tasks/",
        {"priority": "high"},
    )
    assert response.status_code == 200
    assert len(response.data) == 2


@pytest.mark.django_db
def test_create_task(authenticated_client, project):
    data = {
        "project": project.id,
        "name": "task تستی",
        "description": "توضیحات",
        "priority": "medium",
    }
    response = authenticated_client.post("/api/tasks/", data=data)
    assert response.status_code == 201
    assert response.data["name"] == "task تستی"


@pytest.mark.django_db
def test_create_task_other_project(authenticated_client, another_project):
    data = {
        "project": another_project.id,
        "name": "task تستی",
        "priority": "medium",
    }
    response = authenticated_client.post("/api/tasks/", data=data)
    assert response.status_code == 400


@pytest.mark.django_db
def test_get_task(authenticated_client, task):
    response = authenticated_client.get(f"/api/tasks/{task.id}/")
    assert response.status_code == 200
    assert response.data["name"] == task.name


@pytest.mark.django_db
def test_get_other_user_task(authenticated_client, another_user):
    other_project = ProjectFactory(owner=another_user)
    other_task = TaskFactory(project=other_project)

    response = authenticated_client.get(f"/api/tasks/{other_task.id}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_update_task(authenticated_client, task):
    data = {"name": "اسم جدید"}
    response = authenticated_client.patch(
        f"/api/tasks/{task.id}/",
        data=data,
    )
    assert response.status_code == 200
    assert response.data["name"] == "اسم جدید"


@pytest.mark.django_db
def test_delete_task(authenticated_client, task):
    response = authenticated_client.delete(f"/api/tasks/{task.id}/")
    assert response.status_code == 204


@pytest.mark.django_db
def test_high_priority_tasks(authenticated_client, user):
    project = ProjectFactory(owner=user)
    TaskFactory(project=project, priority="high")
    TaskFactory(project=project, priority="high")
    TaskFactory(project=project, priority="low")

    response = authenticated_client.get("/api/tasks/high_priority/")
    assert response.status_code == 200
    assert len(response.data) == 2


@pytest.mark.django_db
def test_unauthenticated_cannot_list_tasks(api_client):

    response = api_client.get("/api/tasks/")
    assert response.status_code == 401
