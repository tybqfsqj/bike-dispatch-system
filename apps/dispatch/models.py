from django.db import models
from django.conf import settings
import math


def haversine(lat1, lng1, lat2, lng2):
    R = 6371
    phi1, phi2 = math.radians(float(lat1)), math.radians(float(lat2))
    dphi = math.radians(float(lat2) - float(lat1))
    dlambda = math.radians(float(lng2) - float(lng1))
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))


class DispatchOrder(models.Model):
    TYPE_REBALANCE = "rebalance"
    TYPE_REPAIR = "repair"
    TYPE_RETRIEVAL = "retrieval"
    TYPE_CHOICES = [
        (TYPE_REBALANCE, "调度均衡"),
        (TYPE_REPAIR, "维修派单"),
        (TYPE_RETRIEVAL, "违停回收"),
    ]
    PRIORITY_LOW = "low"
    PRIORITY_MEDIUM = "medium"
    PRIORITY_HIGH = "high"
    PRIORITY_CHOICES = [
        (PRIORITY_LOW, "低"),
        (PRIORITY_MEDIUM, "中"),
        (PRIORITY_HIGH, "高"),
    ]
    STATUS_PENDING_ASSIGN = "pending_assign"
    STATUS_PENDING = "pending"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_COMPLETED = "completed"
    STATUS_ARCHIVED = "archived"
    STATUS_CHOICES = [
        (STATUS_PENDING_ASSIGN, "待派发"),
        (STATUS_PENDING, "待处理"),
        (STATUS_IN_PROGRESS, "处理中"),
        (STATUS_COMPLETED, "已完成"),
        (STATUS_ARCHIVED, "已归档"),
    ]

    order_no = models.CharField(max_length=50, unique=True, verbose_name="工单编号")
    order_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="工单类型")
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM, verbose_name="优先级")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING_ASSIGN, verbose_name="状态")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="created_orders", verbose_name="创建人")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_orders", verbose_name="执行人")
    fault_report = models.ForeignKey("faults.FaultReport", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="关联故障")
    bikes = models.ManyToManyField("bikes.Bike", blank=True, verbose_name="涉及单车")
    source_zone = models.ForeignKey("bikes.ParkingZone", on_delete=models.SET_NULL, null=True, blank=True, related_name="source_orders", verbose_name="来源区域")
    target_zone = models.ForeignKey("bikes.ParkingZone", on_delete=models.SET_NULL, null=True, blank=True, related_name="target_orders", verbose_name="目标区域")
    description = models.TextField(blank=True, verbose_name="工单描述")
    scheduled_at = models.DateTimeField(null=True, blank=True, verbose_name="计划执行时间")
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name="完成时间")
    acceptance_photo = models.ImageField(upload_to="acceptance/", null=True, blank=True, verbose_name="验收照片")
    acceptance_note = models.TextField(blank=True, verbose_name="验收备注")
    accepted_at = models.DateTimeField(null=True, blank=True, verbose_name="验收时间")
    accepted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="accepted_orders", verbose_name="验收人")
    urge_count = models.IntegerField(default=0, verbose_name="催办次数")
    transfer_log = models.JSONField(default=list, blank=True, verbose_name="转派记录")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "dispatch_dispatchorder"
        verbose_name = "调度工单"
        verbose_name_plural = "调度工单"
        ordering = ["-created_at"]

    def __str__(self):
        return self.order_no

    def get_target_location(self):
        if self.fault_report and self.fault_report.latitude and self.fault_report.longitude:
            return float(self.fault_report.latitude), float(self.fault_report.longitude)
        if self.target_zone and self.target_zone.center_lat and self.target_zone.center_lng:
            return float(self.target_zone.center_lat), float(self.target_zone.center_lng)
        return None
# 自动派单逻辑
    def auto_assign(self):
        from apps.accounts.models import User
        candidates = User.objects.filter(role=User.ROLE_DISPATCHER, is_active=True,
                                          last_lat__isnull=False, last_lng__isnull=False)
        if not candidates.exists():
            return None
        target = self.get_target_location()
        best, best_score = None, float("inf")
        for u in candidates:
            load = u.assigned_orders.filter(status__in=[
                self.STATUS_PENDING, self.STATUS_IN_PROGRESS
            ]).count()
            if target:
                dist = haversine(u.last_lat, u.last_lng, target[0], target[1])
            else:
                dist = 0
            score = dist * 0.6 + load * 2 * 0.4
            if score < best_score:
                best_score = score
                best = u
        if best:
            self.assigned_to = best
            self.status = self.STATUS_PENDING
            self.save(update_fields=["assigned_to", "status", "updated_at"])
        return best
