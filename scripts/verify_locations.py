#!/usr/bin/env python
import os, sys, django, json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.bikes.models import Bike


def point_in_polygon(lat, lng, pts):
    n = len(pts)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]['lng'], pts[i]['lat']
        xj, yj = pts[j]['lng'], pts[j]['lat']
        if ((yi > lat) != (yj > lat)) and (lng < (xj - xi) * (lat - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


total = outside = 0
for bike in Bike.objects.select_related("parking_zone").exclude(parking_zone=None):
    zone = bike.parking_zone
    if not zone.boundary:
        continue
    pts = json.loads(zone.boundary)
    total += 1
    lat, lng = float(bike.latitude), float(bike.longitude)
    if not point_in_polygon(lat, lng, pts):
        outside += 1
        print(f"OUTSIDE: {bike.bike_no} lat={lat} lng={lng} zone={zone.name}")

print(f"\n总计 {total} 辆，{outside} 辆在停车区外，{total-outside} 辆在停车区内")

with open("scripts/verify_result.txt", "w", encoding="utf-8") as f:
    f.write(f"total={total} outside={outside} inside={total-outside}\n")
