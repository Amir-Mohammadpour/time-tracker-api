import pytest
from django.utils import timezone

from .factories import ProjectFactory, TaskFactory, TimeEntryFactory


@pytest.mark.django_db
def test_start_timer(authenticated_client, task):
    data = {
        "task": task.id,
        "note": "شروع کار",
    }
    response = authenticated_client.post("/api/tracker/start/", data=data)
    assert response.status_code == 201
    assert response.data["end_time"] is None


@pytest.mark.django_db
def test_start_timer_already_running(authenticated_client, user, task):
    TimeEntryFactory(user=user, task=task)

    data = {"task": task.id}
    response = authenticated_client.post("/api/tracker/start/", data=data)
    assert response.status_code == 400


@pytest.mark.django_db
def test_start_timer_inactive_project(authenticated_client, user):
    project = ProjectFactory(owner=user, is_active=False)
    task = TaskFactory(project=project)

    data = {"task": task.id}
    response = authenticated_client.post("/api/tracker/start/", data=data)
    assert response.status_code == 400


@pytest.mark.django_db
def test_stop_timer(authenticated_client, user, task):
    TimeEntryFactory(user=user, task=task)

    response = authenticated_client.post("/api/tracker/stop/")
    assert response.status_code == 200
    assert response.data["end_time"] is not None
    assert response.data["is_running"] is False


@pytest.mark.django_db
def test_stop_timer_not_running(authenticated_client):
    response = authenticated_client.post("/api/tracker/stop/")
    assert response.status_code == 400


@pytest.mark.django_db
def test_current_timer(authenticated_client, user, task):
    entry = TimeEntryFactory(user=user, task=task)

    response = authenticated_client.get("/api/tracker/current/")
    assert response.status_code == 200
    assert response.data["id"] == entry.id
    assert response.data["is_running"] is True


@pytest.mark.django_db
def test_current_timer_not_running(authenticated_client):
    response = authenticated_client.get("/api/tracker/current/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_list_entries(authenticated_client, user, another_user, task):
    other_project = ProjectFactory(owner=another_user)
    other_task = TaskFactory(project=other_project)

    TimeEntryFactory(user=user, task=task)
    TimeEntryFactory(user=user, task=task)
    TimeEntryFactory(user=another_user, task=other_task)

    response = authenticated_client.get("/api/tracker/entries/")
    assert response.status_code == 200
    assert len(response.data) == 2


@pytest.mark.django_db
def test_filter_entries_running(authenticated_client, user, task):
    running_entry = TimeEntryFactory(user=user, task=task)
    stopped_entry = TimeEntryFactory(user=user, task=task)
    stopped_entry.stop()

    response = authenticated_client.get(
        "/api/tracker/entries/",
        {"running": "true"},
    )
    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["id"] == running_entry.id


@pytest.mark.django_db
def test_report(authenticated_client, user, task):
    entry = TimeEntryFactory(user=user, task=task)
    entry.stop()

    response = authenticated_client.get("/api/tracker/report/")
    assert response.status_code == 200
    assert "total_hours" in response.data
    assert "by_project" in response.data
    assert "by_task" in response.data


@pytest.mark.django_db
def test_unauthenticated_cannot_start_timer(api_client, task):
    data = {"task": task.id}
    response = api_client.post("/api/tracker/start/", data=data)
    assert response.status_code == 401
