from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.projects.models import Project

from .models import Task
from .serializers import (
    TaskCreateSerializer,
    TaskSerializer,
    TaskUpdateSerializer,
)


class IsTaskOwner(permissions.BasePermission):
    message = "شما مجاز به انجام این عملیات نیستید"

    def has_object_permission(self, request, view, obj):
        return obj.project.owner == request.user


class TaskViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsTaskOwner]

    def get_queryset(self):
        queryset = Task.objects.filter(
            project__owner=self.request.user,
        ).select_related("project")

        project_id = self.request.query_params.get("project")
        priority = self.request.query_params.get("priority")

        if project_id:
            queryset = queryset.filter(project_id=project_id)

        if priority:
            queryset = queryset.filter(priority=priority)

        return queryset

    def get_serializer_class(self):
        if self.action == "create":
            return TaskCreateSerializer
        if self.action in ["update", "partial_update"]:
            return TaskUpdateSerializer
        return TaskSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        return context

    @action(
        detail=False,
        methods=["get"],
        url_path="high_priority",
    )
    def high_priority(self, request):
        queryset = self.get_queryset().filter(priority="high")
        serializer = TaskSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
