#!/usr/bin/env python
"""
Fix existing ViolationRecord rows where description doesn't match violation_type.
Run: python scripts/fix_violation_descriptions.py
"""
import os, sys, django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.violations.models import ViolationRecord

DESCRIPTIONS = {
    "illegal_parking": "违规停车，停放在非指定区域",
    "damage":          "人为损坏单车，造成车辆损坏",
    "theft":           "涉嫌盗窃单车",
    "other":           "其他违规行为",
}

fixed = 0
for vtype, correct_desc in DESCRIPTIONS.items():
    # Records whose type doesn't match the generic illegal_parking description
    wrong = ViolationRecord.objects.filter(
        violation_type=vtype
    ).exclude(description=correct_desc)
    count = wrong.count()
    if count:
        wrong.update(description=correct_desc)
        print(f"  fixed {count} record(s): type='{vtype}' → description='{correct_desc}'")
        fixed += count

if fixed:
    print(f"\nDone. {fixed} record(s) updated.")
else:
    print("No mismatched records found.")
