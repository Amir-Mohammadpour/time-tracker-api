from datetime import timezone

from rest_framework import serializers

from apps.tasks.models import Task

from .models import TimeEntry


class TimeEntrySerializer(serializers.ModelSerializer):
    task_name = serializers.SerializerMethodField()
    project_name = serializers.SerializerMethodField()
    duration_in_hours = serializers.SerializerMethodField()
    is_running = serializers.SerializerMethodField()

    class Meta:
        model = TimeEntry
        fields = [
            "id",
            "task",
            "task_name",
            "project_name",
            "start_time",
            "end_time",
            "duration",
            "duration_in_hours",
            "note",
            "is_running",
        ]
        read_only_fields = ["id", "start_time", "end_time", "duration"]

        def get_task_name(self, obj):
            return obj.task.name

        def get_project_name(self, obj):
            return obj.task.project.name

        def get_duration_in_hours(self, obj):
            return obj.duration_in_hours

        def get_is_running(self, obj):
            return obj.is_running

        def to_representation(self, instance):
            data = super().to_representation(instance)

            if instance.duration:
                total_seconds = int(instance.duration.total_seconds())
                hours = total_seconds // 3600
                minutes = (total_seconds % 3600) // 60
                seconds = total_seconds % 60
                data["duration"] = {
                    "hours": hours,
                    "minutes": minutes,
                    "seconds": seconds,
                }
            return data


class StartTimerSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeEntry
        fields = ["id", "task", "note"]
        read_only_fields = ["id"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            self.fields["task"].queryset = Task.objects.filter(
                project__owner=request.user
            )

    def validate(self, attrs):
        user = self.context["request"].user
        running_entry = TimeEntry.objects.filter(
            user=user,
            end_time__isnull=True,
        ).first()

        if running_entry:
            raise serializers.ValidationError(
                "یک timer در حال اجراست. ابتدا آن را متوقف کنید"
            )
        
        task = attrs.get("task")
        if  not task.project.is_active :
            raise serializers.ValidationError("این پروژه غیر فعال هست")

        return attrs

    def create(self, validated_data):
        user = self.context["request"].user
        return TimeEntry.objects.create(
            user=user,
            start_time=timezone.now(),
            **validated_data,
        )


class StopTimerSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeEntry
        fields = ["id", "note"]
        read_only_fields = ["id"]

    def update(self, instance, validated_data):
        if not instance.is_running:
            raise serializers.ValidationError("این timer قبلاً متوقف شده است")

        instance.note = validated_data.get("note", instance.note)
        instance.stop()
        return instance
