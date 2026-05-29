from django.db import models
from django.conf import settings


class Appeal(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = [
        (STATUS_PENDING, '待审核'),
        (STATUS_APPROVED, '已通过'),
        (STATUS_REJECTED, '已驳回'),
    ]

    violation = models.OneToOneField('violations.ViolationRecord', on_delete=models.CASCADE, related_name='appeal', verbose_name='违规记录')
    appellant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='appeals', verbose_name='申诉人')
    reason = models.TextField(verbose_name='申诉理由')
    evidence = models.ImageField(upload_to='appeals/', blank=True, null=True, verbose_name='申诉证据')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, verbose_name='状态')
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_appeals', verbose_name='审核人')
    review_comment = models.TextField(blank=True, verbose_name='审核意见')
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name='审核时间')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'appeals_appeal'
        verbose_name = '申诉'
        verbose_name_plural = '申诉'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.appellant.username} 申诉 #{self.violation_id}'
