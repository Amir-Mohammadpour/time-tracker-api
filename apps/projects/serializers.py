from rest_framework import serializers
from .models import Project


class ProjectSerializer(serializers.ModelSerializer):
    owner_email = serializers.SerializerMethodField()
    task_count = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            "id",
            "owner_email",
            "name",
            "description",
            "is_active",
            "task_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_owner_email(self, obj):
        return obj.owner.email

    def get_task_count(self, obj):
        return obj.tasks.count()


class ProjectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["id", "name", "description"]
        read_only_fields = ["id"]

    def validate_name(self, value):
        user = self.context["request"].user

        if Project.objects.filter(owner=user, name=value).exists():
            raise serializers.ValidationError("شما قبلاً پروژه‌ای با این نام داشته‌اید")
        return value

    def create(self, validated_data):
        owner = self.context["request"].user

        project = Project.objects.create(
            owner=owner,
            **validated_data,
        )
        return project


class ProjectUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ["id", "name", "description", "is_active"]
        read_only_fields = ["id"]

    def validate_name(self, value):
        user = self.context["request"].user
        instance = self.instance

        if (
            Project.objects.filter(
                owner=user,
                name=value,
            )
            .exclude(pk=instance.pk)
            .exists()
        ):
            raise serializers.ValidationError("شما قبلاً پروژه‌ای با این نام داشته‌اید")
        return value
