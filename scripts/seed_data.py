#!/usr/bin/env python
"""
Run: python scripts/seed_data.py
"""
import os, sys, django, random
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.utils import timezone
from apps.accounts.models import User
from apps.bikes.models import Bike, ParkingZone, RideRecord
from apps.faults.models import FaultReport
from apps.dispatch.models import DispatchOrder
from apps.violations.models import ViolationRecord
from apps.appeals.models import Appeal

# ---- Users ----
users = {}
for role, uname, rname in [
    ("supervisor", "supervisor1", "张监管"),
    ("operations", "operations1", "李运营"),
    ("dispatcher", "dispatcher1", "王调度"),
    ("user",       "user1",       "赵用户"),
    ("user",       "user2",       "钱用户"),
]:
    u, _ = User.objects.get_or_create(username=uname, defaults={
        "role": role, "real_name": rname, "phone": "138" + str(random.randint(10000000,99999999))
    })
    u.set_password("123456")
    u.save()
    users[uname] = u
    print(f"  user: {uname} / 123456  [{role}]")

# ---- Parking Zones ----
# 各区中心坐标使用百度地图(BD-09)实际地理位置
region_centers = [
    ("朝阳区", 39.921, 116.486),
    ("海淀区", 39.981, 116.298),
    ("西城区", 39.912, 116.366),
    ("东城区", 39.928, 116.418),
    ("丰台区", 39.858, 116.287),
]
zones = []
import json
for i, (region, lat, lng) in enumerate(region_centers):
    pts = [{"lat": lat+0.005, "lng": lng}, {"lat": lat, "lng": lng+0.008},
           {"lat": lat-0.005, "lng": lng}, {"lat": lat, "lng": lng-0.008}]
    z, _ = ParkingZone.objects.update_or_create(
        name=f"{region}停车区{i+1}",
        defaults={
            "boundary": json.dumps(pts), "capacity": random.randint(20,50),
            "region": region, "created_by": users["supervisor1"],
            "center_lat": lat, "center_lng": lng,
        }
    )
    zones.append(z)
print(f"  {len(zones)} parking zones")

# ---- Bikes ----
models_list = ["永久C1", "凤凰A2", "飞鸽B3", "捷安特X1", "美利达S2"]
bikes = []
def random_point_in_polygon(pts):
    """在凸多边形内随机生成一个点（通过随机重心坐标）"""
    n = len(pts)
    # 生成 n 个随机权重，归一化后作为重心坐标
    weights = [random.random() for _ in range(n)]
    total = sum(weights)
    weights = [w / total for w in weights]
    lat = sum(weights[i] * pts[i]["lat"] for i in range(n))
    lng = sum(weights[i] * pts[i]["lng"] for i in range(n))
    return round(lat, 7), round(lng, 7)

for i in range(50):
    zone = random.choice(zones)
    import json as _json
    pts = _json.loads(zone.boundary)
    lat, lng = random_point_in_polygon(pts)
    b, _ = Bike.objects.get_or_create(bike_no=f"BK{1000+i}", defaults={
        "model": random.choice(models_list),
        "status": random.choice(["available","available","available","in_use","fault"]),
        "latitude": lat, "longitude": lng,
        "parking_zone": zone,
        "region": zone.region,
        "purchase_date": date.today() - timedelta(days=random.randint(30,730)),
    })
    bikes.append(b)
print(f"  {len(bikes)} bikes")

# ---- Ride Records ----
for i in range(30):
    user = random.choice([users["user1"], users["user2"]])
    bike = random.choice(bikes)
    start = timezone.now() - timedelta(days=random.randint(0,30), hours=random.randint(0,12))
    end = start + timedelta(minutes=random.randint(10,90))
    pts = [{"lat": float(bike.latitude)+j*0.001, "lng": float(bike.longitude)+j*0.001, "ts": str(start)} for j in range(5)]
    RideRecord.objects.get_or_create(user=user, bike=bike, start_time=start, defaults={
        "end_time": end, "trajectory": pts,
        "distance_km": round(random.uniform(0.5, 8.0), 3),
        "fee": round(random.uniform(0.5, 5.0), 2),
    })
print("  30 ride records")

# ---- Fault Reports ----
fault_bikes = random.sample(bikes, 8)
faults = []
for b in fault_bikes:
    f, _ = FaultReport.objects.get_or_create(bike=b, defaults={
        "reported_by": random.choice([users["user1"], users["user2"]]),
        "fault_type": random.choice(["mechanical","electrical","appearance","other"]),
        "description": "单车出现故障，需要维修处理",
        "latitude": b.latitude, "longitude": b.longitude,
        "status": random.choice(["pending","assigned","resolved"]),
    })
    faults.append(f)
print(f"  {len(faults)} fault reports")

# ---- Dispatch Orders ----
import uuid
for i in range(10):
    order_no = "DO" + timezone.now().strftime("%Y%m%d") + str(i).zfill(4)
    DispatchOrder.objects.get_or_create(order_no=order_no, defaults={
        "order_type": random.choice(["rebalance","repair","retrieval"]),
        "priority": random.choice(["low","medium","high"]),
        "status": random.choice(["pending","in_progress","completed"]),
        "created_by": users["dispatcher1"],
        "assigned_to": users["dispatcher1"],
        "description": f"调度工单 #{i+1}",
        "source_zone": random.choice(zones),
        "target_zone": random.choice(zones),
    })
print("  10 dispatch orders")

# ---- Violations ----
VIOLATION_DESCRIPTIONS = {
    "illegal_parking": "违规停车，停放在非指定区域",
    "damage":          "人为损坏单车，造成车辆损坏",
    "theft":           "涉嫌盗窃单车",
    "other":           "其他违规行为",
}
violations = []
for i in range(6):
    user = random.choice([users["user1"], users["user2"]])
    bike = random.choice(bikes)
    vtype = random.choice(["illegal_parking", "damage", "other"])
    v, _ = ViolationRecord.objects.get_or_create(
        user=user, bike=bike,
        occurred_at=timezone.now()-timedelta(days=random.randint(1,20)),
        defaults={
            "violation_type": vtype,
            "description": VIOLATION_DESCRIPTIONS[vtype],
            "fine_amount": random.choice([10, 20, 50]),
            "status": "active",
            "recorded_by": users["operations1"],
        }
    )
    violations.append(v)
print(f"  {len(violations)} violations")

# ---- Appeals ----
APPEAL_REASONS = {
    "illegal_parking": "本人并未违规停车，请求撤销处罚",
    "damage":          "本人并未人为损坏单车，请求撤销处罚",
    "theft":           "本人并未盗窃单车，请求撤销处罚",
    "other":           "本人并未存在违规行为，请求撤销处罚",
}
for v in violations[:2]:
    if not hasattr(v, "appeal"):
        try:
            Appeal.objects.create(
                violation=v, appellant=v.user,
                reason=APPEAL_REASONS.get(v.violation_type, "本人并未存在违规行为，请求撤销处罚"),
                status="pending",
            )
            v.status = "appealed"
            v.save(update_fields=["status"])
        except Exception:
            pass
print("  2 appeals")

print("\nSeed data complete! Login accounts:")
print("  supervisor1 / 123456  (监管用户)")
print("  operations1 / 123456  (运营用户)")
print("  dispatcher1 / 123456  (调度用户)")
print("  user1       / 123456  (普通用户)")
