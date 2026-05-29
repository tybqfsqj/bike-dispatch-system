from django.db import models
from django.conf import settings


class ParkingZone(models.Model):
    STATUS_ACTIVE = 'active'
    STATUS_INACTIVE = 'inactive'
    STATUS_CHOICES = [(STATUS_ACTIVE, '启用'), (STATUS_INACTIVE, '停用')]

    name = models.CharField(max_length=100, verbose_name='区域名称')
    boundary = models.TextField(help_text='GeoJSON polygon string', verbose_name='边界坐标', blank=True, default='')
    center_lat = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name='中心纬度')
    center_lng = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, verbose_name='中心经度')
    capacity = models.PositiveIntegerField(default=0, verbose_name='容量')
    price_per_km = models.DecimalField(max_digits=6, decimal_places=2, default=2.00, verbose_name='收费标准(元/公里)')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE, verbose_name='状态')
    region = models.CharField(max_length=100, verbose_name='所属区域')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'bikes_parkingzone'
        verbose_name = '停车区域'
        verbose_name_plural = '停车区域'

    def __str__(self):
        return self.name


class Bike(models.Model):
    STATUS_AVAILABLE = 'available'
    STATUS_IN_USE = 'in_use'
    STATUS_FAULT = 'fault'
    STATUS_DISPATCHED = 'dispatched'
    STATUS_RETIRED = 'retired'
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, '可用'),
        (STATUS_IN_USE, '使用中'),
        (STATUS_FAULT, '故障'),
        (STATUS_DISPATCHED, '调度中'),
        (STATUS_RETIRED, '报废'),
    ]

    bike_no = models.CharField(max_length=50, unique=True, verbose_name='单车编号')
    model = models.CharField(max_length=100, verbose_name='型号')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE, verbose_name='状态')
    latitude = models.DecimalField(max_digits=10, decimal_places=7, verbose_name='纬度')
    longitude = models.DecimalField(max_digits=10, decimal_places=7, verbose_name='经度')
    parking_zone = models.ForeignKey(ParkingZone, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='停车区域')
    region = models.CharField(max_length=100, verbose_name='所属区域')
    purchase_date = models.DateField(verbose_name='购入日期')
    last_maintained = models.DateField(null=True, blank=True, verbose_name='最近维护日期')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'bikes_bike'
        verbose_name = '单车'
        verbose_name_plural = '单车'

    def __str__(self):
        return self.bike_no


class RideRecord(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name='用户')
    bike = models.ForeignKey(Bike, on_delete=models.CASCADE, verbose_name='单车')
    start_time = models.DateTimeField(verbose_name='开始时间')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='结束时间')
    trajectory = models.JSONField(default=list, verbose_name='骑行轨迹')
    distance_km = models.DecimalField(max_digits=8, decimal_places=3, default=0, verbose_name='距离(km)')
    fee = models.DecimalField(max_digits=8, decimal_places=2, default=0, verbose_name='费用')

    class Meta:
        db_table = 'bikes_riderecord'
        verbose_name = '骑行记录'
        verbose_name_plural = '骑行记录'
