from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models

from .manager import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, verbose_name="ایمیل")
    full_name = models.CharField(max_length=255, verbose_name="نام کامل")
    bio = models.TextField(blank=True, verbose_name="بیوگرافی")
    is_active = models.BooleanField(default=True, verbose_name="فعال")
    is_staff = models.BooleanField(default=False, verbose_name="دسترسی به ادمین")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت‌نام")

    objects = UserManager()

    USERNAME_FIELD = "email"

    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"
        ordering = ["-created_at"]

    def __str__(self):
        return self.email
