from rest_framework import serializers

from apps.projects.models import Project

from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    project_name = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            "id",
            "project",
            "project_name",
            "name",
            "description",
            "priority",
            "estimated_hours",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def get_project_name(self, obj):
        return obj.project.name


class TaskCreateSerializer(serializers.ModelSerializer):
    project = serializers.PrimaryKeyRelatedField(queryset=Project.objects.none())

    class Meta:
        model = Task
        fields = [
            "id",
            "project",
            "name",
            "description",
            "priority",
            "estimated_hours",
        ]
        read_only_fields = ["id"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            self.fields["project"].queryset = Project.objects.filter(owner=request.user)

    def validate(self, attrs):
        project = attrs.get("project")
        name = attrs.get("name")

        if Task.objects.filter(project=project, name=name).exists():
            raise serializers.ValidationError(
                {"name": "این task قبلاً در این پروژه وجود دارد"}
            )
        return attrs

    def create(self, validated_data):
        return Task.objects.create(**validated_data)


class TaskUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            "id",
            "name",
            "description",
            "priority",
            "estimated_hours",
        ]
        read_only_fields = ["id"]

    def validate_name(self, value):
        instance = self.instance
        if (
            Task.objects.filter(
                project=instance.project,
                name=value,
            )
            .exclude(pk=instance.pk)
            .exists()
        ):
            raise serializers.ValidationError("این task قبلاً در این پروژه وجود دارد")
        return value
