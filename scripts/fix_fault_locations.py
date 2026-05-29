#!/usr/bin/env python
"""
将故障报告的坐标修正为对应单车当前坐标（单车坐标已在停车区内）。
Run: python scripts/fix_fault_locations.py
"""
import os, sys, django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.faults.models import FaultReport

fixed = 0
for fault in FaultReport.objects.select_related("bike").exclude(bike=None):
    bike = fault.bike
    fault.latitude = bike.latitude
    fault.longitude = bike.longitude
    fault.save(update_fields=["latitude", "longitude"])
    fixed += 1

print(f"已修正 {fixed} 条故障报告坐标")
