import uuid
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST
from apps.accounts.decorators import role_required
from .models import DispatchOrder
from .forms import DispatchOrderForm, AcceptForm, TransferForm


def _generate_order_no():
    return "DO" + timezone.now().strftime("%Y%m%d%H%M%S") + uuid.uuid4().hex[:4].upper()


@login_required
@role_required("dispatcher", "operations", "supervisor")
def dispatch_list(request):
    qs = DispatchOrder.objects.select_related("created_by", "assigned_to")
    status = request.GET.get("status", "")
    order_type = request.GET.get("order_type", "")
    priority = request.GET.get("priority", "")
    order_no = request.GET.get("order_no", "")
    if status: qs = qs.filter(status=status)
    if order_type: qs = qs.filter(order_type=order_type)
    if priority: qs = qs.filter(priority=priority)
    if order_no: qs = qs.filter(order_no__icontains=order_no)
    paginator = Paginator(qs, 15)
    page = paginator.get_page(request.GET.get("page", 1))
    return render(request, "dispatch/list.html", {
        "page": page, "status": status, "order_type": order_type,
        "priority": priority, "order_no": order_no,
        "status_choices": DispatchOrder.STATUS_CHOICES,
        "type_choices": DispatchOrder.TYPE_CHOICES,
        "priority_choices": DispatchOrder.PRIORITY_CHOICES,
    })


def _zone_to_dict(zone):
    if not zone:
        return None
    boundary = []
    if zone.boundary:
        try:
            boundary = json.loads(zone.boundary)
        except (json.JSONDecodeError, TypeError):
            boundary = []
    return {
        "name": zone.name,
        "boundary": boundary,
        "center_lat": float(zone.center_lat) if zone.center_lat else None,
        "center_lng": float(zone.center_lng) if zone.center_lng else None,
    }


@login_required
@role_required("dispatcher", "operations", "supervisor")
def dispatch_detail(request, pk):
    order = get_object_or_404(DispatchOrder.objects.select_related(
        "created_by", "assigned_to", "accepted_by", "fault_report", "source_zone", "target_zone"
    ), pk=pk)
    accept_form = AcceptForm() if order.status == DispatchOrder.STATUS_IN_PROGRESS else None
    transfer_form = TransferForm() if order.status in [
        DispatchOrder.STATUS_PENDING, DispatchOrder.STATUS_IN_PROGRESS
    ] else None

    source_zone_data = _zone_to_dict(order.source_zone)
    target_zone_data = _zone_to_dict(order.target_zone)

    bikes_data = [
        {"bike_no": b.bike_no, "lat": float(b.latitude), "lng": float(b.longitude)}
        for b in order.bikes.all() if b.latitude and b.longitude
    ]

    fault_location = None
    if order.fault_report and order.fault_report.latitude and order.fault_report.longitude:
        fault_location = {
            "lat": float(order.fault_report.latitude),
            "lng": float(order.fault_report.longitude),
        }

    has_map = bool(source_zone_data or target_zone_data or bikes_data or fault_location)

    return render(request, "dispatch/detail.html", {
        "order": order, "accept_form": accept_form, "transfer_form": transfer_form,
        "source_zone_json": json.dumps(source_zone_data),
        "target_zone_json": json.dumps(target_zone_data),
        "bikes_json": json.dumps(bikes_data),
        "fault_location_json": json.dumps(fault_location),
        "has_map": has_map,
    })


@login_required
@role_required("dispatcher", "operations")
def dispatch_add(request):
    if request.method == "POST":
        form = DispatchOrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.order_no = _generate_order_no()
            order.created_by = request.user
            order.save()
            form.save_m2m()
            messages.success(request, "调度工单创建成功")
            return redirect("dispatch:list")
    else:
        form = DispatchOrderForm()
    return render(request, "dispatch/form.html", {"form": form, "title": "新建调度工单"})


@login_required
@role_required("dispatcher", "operations")
def dispatch_edit(request, pk):
    order = get_object_or_404(DispatchOrder, pk=pk)
    if request.method == "POST":
        form = DispatchOrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, "调度工单已更新")
            return redirect("dispatch:list")
    else:
        form = DispatchOrderForm(instance=order)
    return render(request, "dispatch/form.html", {"form": form, "title": "编辑调度工单", "order": order})


@login_required
@role_required("dispatcher", "operations")
@require_POST
def dispatch_delete(request, pk):
    order = get_object_or_404(DispatchOrder, pk=pk)
    order.delete()
    messages.success(request, "调度工单已删除")
    return redirect("dispatch:list")

# 智能派单算法
@login_required
@role_required("operations", "supervisor")
@require_POST
def dispatch_auto_assign(request, pk):
    order = get_object_or_404(DispatchOrder, pk=pk)
    if order.status != DispatchOrder.STATUS_PENDING_ASSIGN:
        return JsonResponse({"ok": False, "msg": "工单状态不允许派单"})
    assigned = order.auto_assign()
    if assigned:
        name = assigned.real_name or assigned.username
        return JsonResponse({"ok": True, "msg": f"已派给 {name}"})
    return JsonResponse({"ok": False, "msg": "暂无可用调度员"})


@login_required
@role_required("dispatcher")
@require_POST
def dispatch_start(request, pk):
    order = get_object_or_404(DispatchOrder, pk=pk)
    if order.assigned_to != request.user or order.status != DispatchOrder.STATUS_PENDING:
        messages.error(request, "无权操作或状态不符")
        return redirect("dispatch:detail", pk=pk)
    order.status = DispatchOrder.STATUS_IN_PROGRESS
    order.save(update_fields=["status", "updated_at"])
    messages.success(request, "工单已开始处理")
    return redirect("dispatch:detail", pk=pk)


@login_required
@role_required("dispatcher")
@require_POST
def dispatch_accept(request, pk):
    order = get_object_or_404(DispatchOrder, pk=pk)
    if order.assigned_to != request.user or order.status != DispatchOrder.STATUS_IN_PROGRESS:
        messages.error(request, "无权操作或状态不符")
        return redirect("dispatch:detail", pk=pk)
    form = AcceptForm(request.POST, request.FILES)
    if form.is_valid():
        order.acceptance_note = form.cleaned_data["acceptance_note"]
        if form.cleaned_data.get("acceptance_photo"):
            order.acceptance_photo = form.cleaned_data["acceptance_photo"]
        order.accepted_at = timezone.now()
        order.accepted_by = request.user
        order.completed_at = timezone.now()
        order.status = DispatchOrder.STATUS_COMPLETED
        order.save()
        messages.success(request, "工单已验收完成")
    else:
        messages.error(request, "请填写验收备注")
    return redirect("dispatch:detail", pk=pk)


@login_required
@role_required("operations", "supervisor")
@require_POST
def dispatch_urge(request, pk):
    order = get_object_or_404(DispatchOrder, pk=pk)
    order.urge_count += 1
    order.save(update_fields=["urge_count", "updated_at"])
    return JsonResponse({"ok": True, "urge_count": order.urge_count})


@login_required
@role_required("dispatcher", "operations", "supervisor")
@require_POST
def dispatch_transfer(request, pk):
    order = get_object_or_404(DispatchOrder, pk=pk)
    form = TransferForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"ok": False, "msg": "参数错误"})
    from apps.accounts.models import User
    try:
        new_user = User.objects.get(pk=form.cleaned_data["to_user"], role=User.ROLE_DISPATCHER)
    except User.DoesNotExist:
        return JsonResponse({"ok": False, "msg": "目标调度员不存在"})
    log = list(order.transfer_log)
    log.append({
        "from": order.assigned_to.username if order.assigned_to else "",
        "to": new_user.username,
        "reason": form.cleaned_data["reason"],
        "time": timezone.now().isoformat(),
    })
    order.transfer_log = log
    order.assigned_to = new_user
    order.status = DispatchOrder.STATUS_PENDING
    order.save(update_fields=["transfer_log", "assigned_to", "status", "updated_at"])
    name = new_user.real_name or new_user.username
    return JsonResponse({"ok": True, "msg": f"已转派给 {name}"})


@login_required
@role_required("operations", "supervisor")
@require_POST
def dispatch_archive(request, pk):
    order = get_object_or_404(DispatchOrder, pk=pk)
    if order.status != DispatchOrder.STATUS_COMPLETED:
        return JsonResponse({"ok": False, "msg": "只有已完成工单可归档"})
    order.status = DispatchOrder.STATUS_ARCHIVED
    order.save(update_fields=["status", "updated_at"])
    return JsonResponse({"ok": True})


@login_required
@role_required("dispatcher", "operations", "supervisor")
def dispatch_route(request, pk):
    order = get_object_or_404(DispatchOrder, pk=pk)
    target = order.get_target_location()
    staff = order.assigned_to

    bikes_data = [
        {"bike_no": b.bike_no, "lat": float(b.latitude), "lng": float(b.longitude)}
        for b in order.bikes.all() if b.latitude and b.longitude
    ]

    return render(request, "dispatch/route.html", {
        "order": order,
        "target_lat": target[0] if target else None,
        "target_lng": target[1] if target else None,
        "staff_lat": float(staff.last_lat) if staff and staff.last_lat else None,
        "staff_lng": float(staff.last_lng) if staff and staff.last_lng else None,
        "source_zone_json": json.dumps(_zone_to_dict(order.source_zone)),
        "target_zone_json": json.dumps(_zone_to_dict(order.target_zone)),
        "bikes_json": json.dumps(bikes_data),
    })


@login_required
@role_required("operations", "supervisor")
def staff_map(request):
    return render(request, "dispatch/staff_map.html")
