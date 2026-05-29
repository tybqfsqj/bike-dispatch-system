from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_SUPERVISOR = "supervisor"
    ROLE_OPERATIONS = "operations"
    ROLE_DISPATCHER = "dispatcher"
    ROLE_USER = "user"
    ROLE_CHOICES = [
        (ROLE_SUPERVISOR, "监管用户"),
        (ROLE_OPERATIONS, "运营用户"),
        (ROLE_DISPATCHER, "调度用户"),
        (ROLE_USER, "普通用户"),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_USER, verbose_name="角色")
    phone = models.CharField(max_length=20, blank=True, verbose_name="手机号")
    real_name = models.CharField(max_length=50, blank=True, verbose_name="真实姓名")
    last_lat = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name="最后纬度")
    last_lng = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name="最后经度")
    last_location_at = models.DateTimeField(null=True, blank=True, verbose_name="最后定位时间")

    class Meta:
        db_table = "accounts_user"
        verbose_name = "用户"
        verbose_name_plural = "用户"

    def get_role_display_name(self):
        return dict(self.ROLE_CHOICES).get(self.role, self.role)

    def is_online(self):
        if not self.last_location_at:
            return False
        from django.utils import timezone
        from datetime import timedelta
        return (timezone.now() - self.last_location_at) < timedelta(minutes=10)
