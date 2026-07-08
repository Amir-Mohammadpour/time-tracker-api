from django.db import models
from django.contrib.auth import get_user_model
from apps.tasks.models import Task

User = get_user_model()


class TimeEntry(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="time_entries",
        verbose_name="تسک",
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="time_entries",
        verbose_name="کاربر",
    )

    start_time = models.DateTimeField(
        verbose_name="زمان شروع",
    )

    end_time = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="زمان پایان",
    )

    duration = models.DurationField(
        null=True,
        blank=True,
        verbose_name="مدت زمان",
    )

    note = models.TextField(
        blank=True,
        verbose_name="یادداشت",
    )

    class Meta:
        verbose_name = "ثبت زمان"
        verbose_name_plural = "ثبت زمان‌ها"
        ordering = ["-start_time"]

    def __str__(self):
        return f"{self.user.email} — {self.task.name} — {self.start_time}"

    @property
    def is_running(self):
        return self.end_time is None

    @property
    def duration_in_hours(self):
        if self.duration:
            return self.duration.total_seconds() / 3600
        else:
            return None

    def stop(self):
        from django.utils import timezone

        self.end_time = timezone.now()
        self.duration = self.end_time - self.start_time
        self.save()
