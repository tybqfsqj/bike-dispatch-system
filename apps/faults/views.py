import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from apps.accounts.decorators import role_required
from apps.bikes.models import Bike, ParkingZone
from .models import FaultReport
from .forms import FaultReportForm


@login_required
@role_required('supervisor', 'dispatcher', 'user')
def fault_list(request):
    qs = FaultReport.objects.select_related('bike', 'reported_by')
    if request.user.role == 'user':
        qs = qs.filter(reported_by=request.user)
    fault_type = request.GET.get('fault_type', '')
    status = request.GET.get('status', '')
    bike_no = request.GET.get('bike_no', '')
    if fault_type:
        qs = qs.filter(fault_type=fault_type)
    if status:
        qs = qs.filter(status=status)
    if bike_no:
        qs = qs.filter(bike__bike_no__icontains=bike_no)
    paginator = Paginator(qs.order_by('-created_at'), 15)
    page = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'faults/list.html', {
        'page': page, 'fault_type': fault_type, 'status': status, 'bike_no': bike_no,
        'type_choices': FaultReport.TYPE_CHOICES,
        'status_choices': FaultReport.STATUS_CHOICES,
    })


@login_required
@role_required('supervisor', 'dispatcher')
def fault_map(request):
    faults = FaultReport.objects.exclude(status='closed').select_related('bike', 'bike__parking_zone').values(
        'id', 'bike__bike_no', 'fault_type', 'status', 'latitude', 'longitude', 'description',
        'bike__parking_zone__name', 'bike__parking_zone__region', 'bike__parking_zone__capacity',
        'bike__parking_zone__status'
    )
    zones = ParkingZone.objects.filter(status='active').values('id', 'name', 'boundary', 'center_lat', 'center_lng')
    type_map = dict(FaultReport.TYPE_CHOICES)
    status_map = dict(FaultReport.STATUS_CHOICES)
    faults_json = json.dumps([{
        'id': f['id'], 'bike_no': f['bike__bike_no'],
        'fault_type': type_map.get(f['fault_type'], f['fault_type']),
        'status': status_map.get(f['status'], f['status']),
        'lat': float(f['latitude']), 'lng': float(f['longitude']),
        'description': f['description'],
        'zone_name': f['bike__parking_zone__name'] or '未分配',
        'zone_region': f['bike__parking_zone__region'] or '',
        'zone_capacity': f['bike__parking_zone__capacity'],
        'zone_status': f['bike__parking_zone__status'] or '',
    } for f in faults])
    zones_json = json.dumps([{
        'id': z['id'], 'name': z['name'], 'boundary': z['boundary'],
        'center_lat': float(z['center_lat']) if z['center_lat'] else None,
        'center_lng': float(z['center_lng']) if z['center_lng'] else None,
    } for z in zones])
    return render(request, 'faults/map.html', {'faults_json': faults_json, 'zones_json': zones_json})


@login_required
@role_required('user')
def fault_report(request):
    if request.method == 'POST':
        form = FaultReportForm(request.POST, request.FILES)
        if form.is_valid():
            fault = form.save(commit=False)
            fault.reported_by = request.user
            fault.save()
            fault.bike.status = Bike.STATUS_FAULT
            fault.bike.save(update_fields=['status'])
            messages.success(request, '故障上报成功')
            return redirect('faults:list')
    else:
        form = FaultReportForm()
    return render(request, 'faults/form.html', {'form': form, 'title': '上报故障'})
