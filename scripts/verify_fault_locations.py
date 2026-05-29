#!/usr/bin/env python
import os, sys, django, json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.faults.models import FaultReport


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
for fault in FaultReport.objects.select_related("bike__parking_zone").exclude(bike__parking_zone=None):
    zone = fault.bike.parking_zone
    if not zone.boundary:
        continue
    pts = json.loads(zone.boundary)
    total += 1
    lat, lng = float(fault.latitude), float(fault.longitude)
    if not point_in_polygon(lat, lng, pts):
        outside += 1
        print(f"OUTSIDE: {fault.bike.bike_no} lat={lat} lng={lng} zone={zone.name}")

with open("scripts/verify_faults_result.txt", "w", encoding="utf-8") as f:
    f.write(f"total={total} outside={outside} inside={total-outside}\n")
print(f"total={total} outside={outside} inside={total-outside}")
