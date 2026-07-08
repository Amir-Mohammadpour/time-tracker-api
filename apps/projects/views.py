from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Project
from .serializers import (
    ProjectCreateSerializer,
    ProjectSerializer,
    ProjectUpdateSerializer,
)


class IsOwner(permissions.BasePermission):
    message = "شما مجاز به انجام این عملیات نیستید"

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Project.objects.filter(owner=self.request.user).order_by("-created_at")

    def get_serializer_class(self):
        if self.action == "create":
            return ProjectCreateSerializer
        if self.action in ["update", "partial_update"]:
            return ProjectUpdateSerializer
        return ProjectSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        return context

    @action(
        detail=True,
        methods=["post"],
        url_path="toggle-active",
    )
    def toggle_active(self, request, pk=None):
        project = self.get_object()
        project.is_active = not project.is_active
        project.save()

        return Response(
            {
                "detail": f"پروژه {'فعال' if project.is_active else 'غیرفعال'} شد",
                "is_active": project.is_active,
            },
            status=status.HTTP_200_OK,
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="archived",
    )
    def archived(self, request):
        queryset = self.get_queryset().filter(is_active=False)
        serializer = ProjectSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(
        detail=False,
        methods=["get"],
        url_path="active",
    )
    def active(self, request):
        queryset = self.get_queryset().filter(is_active = True)
        serializer =  ProjectSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

