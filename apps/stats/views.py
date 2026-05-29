from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.db.models import Count, Sum, Avg, F
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from datetime import timedelta
from apps.accounts.decorators import role_required
from apps.bikes.models import Bike, RideRecord
from apps.dispatch.models import DispatchOrder
from apps.faults.models import FaultReport


@login_required
def usage_duration(request):
    return render(request, "stats/usage_duration.html")


@login_required
@role_required("supervisor", "operations", "dispatcher")
def regional_count(request):
    return render(request, "stats/regional_count.html")


@login_required
@role_required("supervisor", "operations")
def dispatch_stats(request):
    return render(request, "stats/dispatch_stats.html")


@login_required
@role_required("supervisor", "operations")
def efficiency_stats(request):
    return render(request, "stats/efficiency.html")


@login_required
@role_required("supervisor", "operations")
def heatmap(request):
    return render(request, "stats/heatmap.html")


@login_required
def api_usage_duration(request):
    period = request.GET.get("period", "week")
    now = timezone.now()
    if request.user.role == "user":
        qs = RideRecord.objects.filter(user=request.user, end_time__isnull=False)
    else:
        qs = RideRecord.objects.filter(end_time__isnull=False)
    if period == "week":
        qs = qs.filter(start_time__gte=now - timedelta(days=7))
        data = list(qs.annotate(day=TruncDate("start_time")).values("day")
                      .annotate(count=Count("id"), total_km=Sum("distance_km")).order_by("day"))
        labels = [d["day"].strftime("%m-%d") for d in data]
    elif period == "month":
        qs = qs.filter(start_time__gte=now - timedelta(days=30))
        data = list(qs.annotate(day=TruncDate("start_time")).values("day")
                      .annotate(count=Count("id"), total_km=Sum("distance_km")).order_by("day"))
        labels = [d["day"].strftime("%m-%d") for d in data]
    else:
        qs = qs.filter(start_time__gte=now - timedelta(days=365))
        data = list(qs.annotate(month=TruncMonth("start_time")).values("month")
                      .annotate(count=Count("id"), total_km=Sum("distance_km")).order_by("month"))
        labels = [d["month"].strftime("%Y-%m") for d in data]
    counts = [d["count"] for d in data]
    kms = [float(d["total_km"] or 0) for d in data]
    return JsonResponse({"labels": labels, "counts": counts, "kms": kms})


@login_required
@role_required("supervisor", "operations", "dispatcher")
def api_regional_count(request):
    data = (Bike.objects.exclude(status="retired").values("region")
                        .annotate(count=Count("id")).order_by("-count"))
    return JsonResponse({"labels": [d["region"] for d in data], "data": [d["count"] for d in data]})


@login_required
def api_riding_trajectory(request):
    ride_id = request.GET.get("ride_id")
    if ride_id:
        try:
            record = RideRecord.objects.get(pk=ride_id, user=request.user)
            return JsonResponse({"trajectory": record.trajectory})
        except RideRecord.DoesNotExist:
            pass
    records = RideRecord.objects.filter(user=request.user).order_by("-start_time")[:10]
    return JsonResponse({"records": [
        {"id": r.id, "start_time": str(r.start_time), "distance_km": float(r.distance_km)}
        for r in records
    ]})


@login_required
@role_required("supervisor", "operations")
def api_dispatch_stats(request):
    by_status = list(DispatchOrder.objects.values("status").annotate(count=Count("id")))
    by_type = list(DispatchOrder.objects.values("order_type").annotate(count=Count("id")))
    by_month = list(
        DispatchOrder.objects.annotate(month=TruncMonth("created_at"))
        .values("month").annotate(count=Count("id")).order_by("month")
    )
    status_map = dict(DispatchOrder.STATUS_CHOICES)
    type_map = dict(DispatchOrder.TYPE_CHOICES)
    return JsonResponse({
        "by_status": [{"name": status_map.get(d["status"], d["status"]), "value": d["count"]} for d in by_status],
        "by_type": [{"name": type_map.get(d["order_type"], d["order_type"]), "value": d["count"]} for d in by_type],
        "months": [d["month"].strftime("%Y-%m") for d in by_month],
        "month_counts": [d["count"] for d in by_month],
    })


@login_required
@role_required("supervisor", "operations")
def api_heatmap_data(request):
    bikes = Bike.objects.exclude(status="retired").values("id", "bike_no", "status", "region", "latitude", "longitude")
    return JsonResponse({"points": [
        {"id": b["id"], "bike_no": b["bike_no"], "status": b["status"],
         "region": b["region"], "lat": float(b["latitude"]), "lng": float(b["longitude"])}
        for b in bikes
    ]})


@login_required
@role_required("supervisor", "operations")
def api_efficiency(request):
    from apps.accounts.models import User
    from django.db.models import ExpressionWrapper, DurationField
    dispatchers = User.objects.filter(role=User.ROLE_DISPATCHER)
    result = []
    for u in dispatchers:
        orders = DispatchOrder.objects.filter(assigned_to=u)
        total = orders.count()
        completed = orders.filter(status=DispatchOrder.STATUS_COMPLETED).count()
        archived = orders.filter(status=DispatchOrder.STATUS_ARCHIVED).count()
        done = completed + archived
        rate = round(done / total * 100, 1) if total else 0
        result.append({"name": u.real_name or u.username, "total": total, "done": done, "rate": rate})
    return JsonResponse({"staff": result})

# 应用openpyxl 导出工单列表
@login_required
@role_required("supervisor", "operations")
def export_dispatch_excel(request):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "工单列表"
    ws.append(["工单编号", "类型", "优先级", "状态", "创建人", "执行人", "催办次数", "创建时间", "完成时间"])
    qs = DispatchOrder.objects.select_related("created_by", "assigned_to").order_by("-created_at")
    status_map = dict(DispatchOrder.STATUS_CHOICES)
    type_map = dict(DispatchOrder.TYPE_CHOICES)
    priority_map = dict(DispatchOrder.PRIORITY_CHOICES)
    for o in qs:
        ws.append([
            o.order_no, type_map.get(o.order_type, o.order_type),
            priority_map.get(o.priority, o.priority), status_map.get(o.status, o.status),
            o.created_by.username if o.created_by else "",
            o.assigned_to.username if o.assigned_to else "",
            o.urge_count,
            o.created_at.strftime("%Y-%m-%d %H:%M") if o.created_at else "",
            o.completed_at.strftime("%Y-%m-%d %H:%M") if o.completed_at else "",
        ])
    resp = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    resp["Content-Disposition"] = "attachment; filename=dispatch_orders.xlsx"
    wb.save(resp)
    return resp

# 应用openpyxl 导出单车列表
@login_required
@role_required("supervisor", "operations")
def export_bikes_excel(request):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "单车列表"
    ws.append(["单车编号", "型号", "状态", "区域", "纬度", "经度", "购入日期"])
    status_map = dict(Bike.STATUS_CHOICES)
    for b in Bike.objects.all().order_by("-created_at"):
        ws.append([b.bike_no, b.model, status_map.get(b.status, b.status), b.region,
                   float(b.latitude), float(b.longitude), str(b.purchase_date)])
    resp = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    resp["Content-Disposition"] = "attachment; filename=bikes.xlsx"
    wb.save(resp)
    return resp

# 应用openpyxl 导出故障列表
@login_required
@role_required("supervisor", "operations", "dispatcher")
def export_faults_excel(request):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "故障列表"
    ws.append(["单车编号", "故障类型", "描述", "状态", "上报人", "上报时间"])
    for fr in FaultReport.objects.select_related("bike", "reported_by").order_by("-created_at"):
        ws.append([fr.bike.bike_no, fr.get_fault_type_display(), fr.description,
                   fr.get_status_display(),
                   fr.reported_by.username if fr.reported_by else "",
                   fr.created_at.strftime("%Y-%m-%d %H:%M") if fr.created_at else ""])
    resp = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    resp["Content-Disposition"] = "attachment; filename=faults.xlsx"
    wb.save(resp)
    return resp
