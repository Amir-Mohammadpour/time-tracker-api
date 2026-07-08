from django.db.models import Count, Sum
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import TimeEntry
from .serializers import (
    StartTimerSerializer,
    StopTimerSerializer,
    TimeEntrySerializer,
)


class TrackerViewSet(viewsets.GenericViewSet):

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return TimeEntry.objects.filter(
            user=self.request.user,
        ).select_related(
            "task",
            "task__project",
        )

    @action(detail=False, methods=["post"], url_path="start")
    def start(self, request):
        serializer = StartTimerSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        entry = serializer.save()

        return Response(
            TimeEntrySerializer(entry).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=False, methods=["post"], url_path="stop")
    def stop(self, request):
        running_entry = TimeEntry.objects.filter(
            user=request.user,
            end_time__isnull=True,
        ).first()

        if not running_entry:
            return Response(
                {"detail": "هیچ timer فعالی وجود ندارد"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = StopTimerSerializer(
            running_entry,
            data=request.data,
            context={"request": request},
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        entry = serializer.save()

        return Response(
            TimeEntrySerializer(entry).data,
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"], url_path="entries")
    def entries(self, request):
        queryset = self.get_queryset()

        project_id = request.query_params.get("project")
        task_id = request.query_params.get("task")

        running = request.query_params.get("running")
        if running == "true":
            queryset = queryset.filter(end_time__isnull = True)

        if project_id:
            queryset = queryset.filter(task__project_id=project_id)
        if task_id:
            queryset = queryset.filter(task_id=task_id)

        serializer = TimeEntrySerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="report")
    def report(self, request):
        queryset = self.get_queryset().filter(end_time__isnull=False)

        total = queryset.aggregate(total_duration=Sum("duration"))

        total_seconds = 0
        if total["total_duration"]:
            total_seconds = total["total_duration"].total_seconds()

        by_project = {}
        for entry in queryset:
            project_name = entry.task.project.name
            if project_name not in by_project:
                by_project[project_name] = 0
            if entry.duration:
                by_project[project_name] += entry.duration.total_seconds()

        by_task = {}
        for entry in queryset:
            task_name = entry.task.name
            if task_name not in by_task:
                by_task[task_name] = 0
            if entry.duration:
                by_task[task_name] += entry.duration.total_seconds()

        return Response(
            {
                "total_hours": round(total_seconds / 3600, 2),
                "by_project": [
                    {
                        "project": name,
                        "hours": round(seconds / 3600, 2),
                    }
                    for name, seconds in by_project.items()
                ],
                "by_task": [
                    {
                        "task": name,
                        "hours": round(seconds / 3600, 2),
                    }
                    for name, seconds in by_task.items()
                ],
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"], url_path="current")
    def current(self, request):
        running_entry = TimeEntry.objects.filter(
            user=request.user,
            end_time__isnull=True,
        ).first()

        if not running_entry:
            return Response(
                {"detail": "هیچ timer فعالی وجود ندارد"},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            TimeEntrySerializer(running_entry).data,
            status=status.HTTP_200_OK,
        )
