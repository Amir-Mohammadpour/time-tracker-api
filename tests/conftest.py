import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from .factories import (
    ProjectFactory,
    TaskFactory,
    TimeEntryFactory,
    UserFactory,
)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    return UserFactory()


@pytest.fixture
def another_user():
    return UserFactory()


@pytest.fixture
def authenticated_client(user):
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
    return client



@pytest.fixture
def another_authenticated_client(another_user):
    client = APIClient()
    refresh = RefreshToken.for_user(another_user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
    return client


@pytest.fixture
def project(user):
    return ProjectFactory(owner=user)


@pytest.fixture
def another_project(another_user):
    return ProjectFactory(owner=another_user)


@pytest.fixture
def task(project):
    return TaskFactory(project=project)


@pytest.fixture
def time_entry(user, task):
    return TimeEntryFactory(user=user, task=task)


@pytest.fixture
def inactive_project(user):
    return ProjectFactory(owner=user, is_active=False)