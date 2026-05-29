#!/usr/bin/env python
"""
将数据库中所有单车的坐标修正到其所属停车区多边形内部。
Run: python scripts/fix_bike_locations.py
"""
import os, sys, django, random, json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.bikes.models import Bike


def random_point_in_polygon(pts):
    """在凸多边形内随机生成一个点（重心坐标法，保证在多边形内部）"""
    n = len(pts)
    weights = [random.random() for _ in range(n)]
    total = sum(weights)
    weights = [w / total for w in weights]
    lat = sum(weights[i] * pts[i]["lat"] for i in range(n))
    lng = sum(weights[i] * pts[i]["lng"] for i in range(n))
    return round(lat, 7), round(lng, 7)


fixed = 0
skipped = 0

for bike in Bike.objects.select_related("parking_zone").exclude(parking_zone=None):
    zone = bike.parking_zone
    if not zone.boundary:
        skipped += 1
        continue
    try:
        pts = json.loads(zone.boundary)
    except (ValueError, TypeError):
        skipped += 1
        continue
    if len(pts) < 3:
        skipped += 1
        continue

    lat, lng = random_point_in_polygon(pts)
    bike.latitude = lat
    bike.longitude = lng
    bike.save(update_fields=["latitude", "longitude"])
    fixed += 1

print(f"已修正 {fixed} 辆单车坐标，跳过 {skipped} 辆")
