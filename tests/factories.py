import factory
from django.contrib.auth import get_user_model

from apps.projects.models import Project
from apps.tasks.models import Task
from apps.tracker.models import TimeEntry

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@test.com")
    full_name = factory.Sequence(lambda n: f"Test User {n}")
    password = factory.PostGenerationMethodCall("set_password", "testpass123")


class ProjectFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Project

    owner = factory.SubFactory(UserFactory)
    name = factory.Sequence(lambda n: f"Project {n}")
    description = "Test project description"
    is_active = True


class TaskFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Task

    project = factory.SubFactory(ProjectFactory)
    name = factory.Sequence(lambda n: f"Task {n}")
    description = "Test task description"
    priority = "medium"
    estimated_hours = 2.50


class TimeEntryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = TimeEntry

    user = factory.SubFactory(UserFactory)
    task = factory.SubFactory(TaskFactory)
    start_time = factory.LazyFunction(
        lambda: __import__(
            "django.utils.timezone", fromlist=["timezone"]
        ).timezone.now()
    )
    note = "Test note"
