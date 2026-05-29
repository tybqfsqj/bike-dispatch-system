from django.db import models
from django.conf import settings


class FaultReport(models.Model):
    TYPE_MECHANICAL = 'mechanical'
    TYPE_ELECTRICAL = 'electrical'
    TYPE_APPEARANCE = 'appearance'
    TYPE_OTHER = 'other'
    TYPE_CHOICES = [
        (TYPE_MECHANICAL, '机械故障'),
        (TYPE_ELECTRICAL, '电气故障'),
        (TYPE_APPEARANCE, '外观损坏'),
        (TYPE_OTHER, '其他'),
    ]
    STATUS_PENDING = 'pending'
    STATUS_ASSIGNED = 'assigned'
    STATUS_RESOLVED = 'resolved'
    STATUS_CLOSED = 'closed'
    STATUS_CHOICES = [
        (STATUS_PENDING, '待处理'),
        (STATUS_ASSIGNED, '已派单'),
        (STATUS_RESOLVED, '已解决'),
        (STATUS_CLOSED, '已关闭'),
    ]

    bike = models.ForeignKey('bikes.Bike', on_delete=models.CASCADE, verbose_name='单车')
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='reported_faults', verbose_name='上报人')
    fault_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name='故障类型')
    description = models.TextField(verbose_name='故障描述')
    latitude = models.DecimalField(max_digits=10, decimal_places=7, verbose_name='纬度')
    longitude = models.DecimalField(max_digits=10, decimal_places=7, verbose_name='经度')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, verbose_name='状态')
    image = models.ImageField(upload_to='faults/', blank=True, null=True, verbose_name='故障图片')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_faults', verbose_name='处理人')
    resolved_at = models.DateTimeField(null=True, blank=True, verbose_name='解决时间')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'faults_faultreport'
        verbose_name = '故障上报'
        verbose_name_plural = '故障上报'

    def __str__(self):
        return f'{self.bike.bike_no} - {self.get_fault_type_display()}'
