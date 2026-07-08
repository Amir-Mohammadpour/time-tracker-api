from django.db import models

from apps.projects.models import Project


class Task(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="tasks",
        verbose_name="پروژه",
    )

    name = models.CharField(
        max_length=255,
        verbose_name="نام task",
    )

    description = models.TextField(
        blank=True,
        verbose_name="توضیحات",
    )

    class Priority(models.TextChoices):
        LOW = "low", "کم"
        MEDIUM = "medium", "متوسط"
        HIGH = "high", "زیاد"

    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )

    estimated_hours = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="ساعت تخمینی",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="تاریخ ساخت",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="آخرین تغییر",
    )

    class Meta:
        verbose_name = "task"
        verbose_name_plural = "task ها"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["project", "name"],
                name="unique_task_name_per_project",
            )
        ]

    def __str__(self):
        return f"{self.project.name} — {self.name}"
