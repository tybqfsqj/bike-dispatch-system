from django.db import models
from django.conf import settings


class ViolationRecord(models.Model):
    TYPE_ILLEGAL_PARKING = 'illegal_parking'
    TYPE_DAMAGE = 'damage'
    TYPE_THEFT = 'theft'
    TYPE_OTHER = 'other'
    TYPE_CHOICES = [
        (TYPE_ILLEGAL_PARKING, '违规停车'),
        (TYPE_DAMAGE, '人为损坏'),
        (TYPE_THEFT, '盗窃'),
        (TYPE_OTHER, '其他'),
    ]
    STATUS_ACTIVE = 'active'
    STATUS_APPEALED = 'appealed'
    STATUS_OVERTURNED = 'overturned'
    STATUS_UPHELD = 'upheld'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, '有效'),
        (STATUS_APPEALED, '申诉中'),
        (STATUS_OVERTURNED, '已撤销'),
        (STATUS_UPHELD, '维持处罚'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='violations', verbose_name='违规用户')
    bike = models.ForeignKey('bikes.Bike', on_delete=models.SET_NULL, null=True, verbose_name='涉及单车')
    violation_type = models.CharField(max_length=30, choices=TYPE_CHOICES, verbose_name='违规类型')
    description = models.TextField(verbose_name='违规描述')
    fine_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0, verbose_name='罚款金额')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE, verbose_name='状态')
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='recorded_violations', verbose_name='记录人')
    occurred_at = models.DateTimeField(verbose_name='发生时间')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'violations_violationrecord'
        verbose_name = '违规记录'
        verbose_name_plural = '违规记录'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} - {self.get_violation_type_display()}'
