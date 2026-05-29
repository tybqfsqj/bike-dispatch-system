from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from apps.bikes.models import Bike
from apps.dispatch.models import DispatchOrder
from apps.faults.models import FaultReport
import json


def ok(data=None, msg="ok"):
    return JsonResponse({"code": 0, "msg": msg, "data": data or {}})

def err(msg, code=1):
    return JsonResponse({"code": code, "msg": msg, "data": {}}, status=400)


@login_required
def bikes_list(request):
    qs = Bike.objects.all().order_by("-created_at")[:50]
    data = [{"id": b.id, "bike_no": b.bike_no, "model": b.model, "status": b.status,
             "lat": float(b.latitude), "lng": float(b.longitude), "region": b.region} for b in qs]
    return ok({"bikes": data})


@login_required
def bike_detail(request, pk):
    try:
        b = Bike.objects.get(pk=pk)
    except Bike.DoesNotExist:
        return err("单车不存在", 404)
    return ok({"id": b.id, "bike_no": b.bike_no, "model": b.model, "status": b.status,
               "lat": float(b.latitude), "lng": float(b.longitude), "region": b.region})


@login_required
@require_http_methods(["GET", "POST"])
def dispatch_list_create(request):
    if request.method == "GET":
        qs = DispatchOrder.objects.select_related("created_by", "assigned_to").order_by("-created_at")[:50]
        data = [{"id": o.id, "order_no": o.order_no, "order_type": o.order_type,
                 "status": o.status, "priority": o.priority,
                 "assigned_to": o.assigned_to.username if o.assigned_to else None,
                 "created_at": o.created_at.isoformat()} for o in qs]
        return ok({"orders": data})
    try:
        body = json.loads(request.body)
    except Exception:
        return err("JSON解析失败")
    import uuid
    from django.utils import timezone
    order = DispatchOrder.objects.create(
        order_no="DO" + timezone.now().strftime("%Y%m%d%H%M%S") + uuid.uuid4().hex[:4].upper(),
        order_type=body.get("order_type", DispatchOrder.TYPE_REPAIR),
        priority=body.get("priority", DispatchOrder.PRIORITY_MEDIUM),
        description=body.get("description", ""),
        created_by=request.user,
    )
    return ok({"id": order.id, "order_no": order.order_no}, msg="工单已创建")


@login_required
def dispatch_detail_api(request, pk):
    try:
        o = DispatchOrder.objects.select_related("created_by", "assigned_to").get(pk=pk)
    except DispatchOrder.DoesNotExist:
        return err("工单不存在", 404)
    return ok({"id": o.id, "order_no": o.order_no, "order_type": o.order_type,
               "status": o.status, "priority": o.priority, "description": o.description,
               "urge_count": o.urge_count,
               "assigned_to": o.assigned_to.username if o.assigned_to else None,
               "created_at": o.created_at.isoformat(),
               "completed_at": o.completed_at.isoformat() if o.completed_at else None})


@login_required
@require_http_methods(["POST"])
def dispatch_assign_api(request, pk):
    try:
        order = DispatchOrder.objects.get(pk=pk)
    except DispatchOrder.DoesNotExist:
        return err("工单不存在", 404)
    assigned = order.auto_assign()
    if assigned:
        return ok({"assigned_to": assigned.username}, msg="派单成功")
    return err("暂无可用调度员")


@login_required
@require_http_methods(["POST"])
def dispatch_urge_api(request, pk):
    try:
        order = DispatchOrder.objects.get(pk=pk)
    except DispatchOrder.DoesNotExist:
        return err("工单不存在", 404)
    order.urge_count += 1
    order.save(update_fields=["urge_count", "updated_at"])
    return ok({"urge_count": order.urge_count})


@login_required
@require_http_methods(["POST"])
def dispatch_archive_api(request, pk):
    try:
        order = DispatchOrder.objects.get(pk=pk)
    except DispatchOrder.DoesNotExist:
        return err("工单不存在", 404)
    if order.status != DispatchOrder.STATUS_COMPLETED:
        return err("只有已完成工单可归档")
    order.status = DispatchOrder.STATUS_ARCHIVED
    order.save(update_fields=["status", "updated_at"])
    return ok(msg="已归档")


@login_required
def faults_list(request):
    qs = FaultReport.objects.select_related("bike", "reported_by").order_by("-created_at")[:50]
    data = [{"id": fr.id, "bike_no": fr.bike.bike_no, "fault_type": fr.fault_type,
             "status": fr.status, "description": fr.description,
             "reported_at": fr.created_at.isoformat()} for fr in qs]
    return ok({"faults": data})


@login_required
def stats_overview(request):
    return ok({
        "total_bikes": Bike.objects.count(),
        "available_bikes": Bike.objects.filter(status=Bike.STATUS_AVAILABLE).count(),
        "fault_bikes": Bike.objects.filter(status=Bike.STATUS_FAULT).count(),
        "pending_orders": DispatchOrder.objects.filter(status__in=[
            DispatchOrder.STATUS_PENDING_ASSIGN, DispatchOrder.STATUS_PENDING,
            DispatchOrder.STATUS_IN_PROGRESS]).count(),
        "open_faults": FaultReport.objects.filter(status=FaultReport.STATUS_PENDING).count(),
    })
