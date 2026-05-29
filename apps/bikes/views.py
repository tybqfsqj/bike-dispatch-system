import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from apps.accounts.decorators import role_required
from .models import Bike, ParkingZone
from .forms import BikeForm, ParkingZoneForm, ParkingZoneEditForm


@login_required
@role_required('supervisor', 'operations', 'user')
def bike_map(request):
    bikes = Bike.objects.exclude(status='retired').values(
        'id', 'bike_no', 'status', 'latitude', 'longitude', 'parking_zone__name'
    )
    bikes_json = json.dumps([{
        'id': b['id'], 'bike_no': b['bike_no'], 'status': b['status'],
        'lat': float(b['latitude']), 'lng': float(b['longitude']),
        'region': b['parking_zone__name'] or '未分配'
    } for b in bikes])
    zones = ParkingZone.objects.filter(status='active').values('id', 'name', 'boundary', 'capacity', 'center_lat', 'center_lng')
    zones_json = json.dumps([{
        'id': z['id'], 'name': z['name'], 'boundary': z['boundary'], 'capacity': z['capacity'],
        'center_lat': float(z['center_lat']) if z['center_lat'] else None,
        'center_lng': float(z['center_lng']) if z['center_lng'] else None,
    } for z in zones])
    return render(request, 'bikes/map.html', {'bikes_json': bikes_json, 'zones_json': zones_json})


@login_required
@role_required('supervisor')
def parking_zones_map(request):
    zones = ParkingZone.objects.all().values('id', 'name', 'boundary', 'capacity', 'status', 'region', 'center_lat', 'center_lng')
    zones_json = json.dumps([{
        'id': z['id'], 'name': z['name'], 'boundary': z['boundary'],
        'capacity': z['capacity'], 'status': z['status'], 'region': z['region'],
        'center_lat': float(z['center_lat']) if z['center_lat'] else None,
        'center_lng': float(z['center_lng']) if z['center_lng'] else None,
    } for z in zones])
    return render(request, 'bikes/parking_zones.html', {'zones_json': zones_json})


def _calc_center(points):
    """用多边形质心公式计算几何中心，适用于复杂多边形"""
    n = len(points)
    if not n:
        return None, None
    if n < 3:
        lat = sum(p['lat'] for p in points) / n
        lng = sum(p['lng'] for p in points) / n
        return round(lat, 7), round(lng, 7)
    area = 0.0
    clat = 0.0
    clng = 0.0
    for i in range(n):
        j = (i + 1) % n
        cross = points[i]['lng'] * points[j]['lat'] - points[j]['lng'] * points[i]['lat']
        area += cross
        clat += (points[i]['lat'] + points[j]['lat']) * cross
        clng += (points[i]['lng'] + points[j]['lng']) * cross
    area /= 2.0
    if abs(area) < 1e-12:
        # 退化多边形，回退到算术平均
        lat = sum(p['lat'] for p in points) / n
        lng = sum(p['lng'] for p in points) / n
        return round(lat, 7), round(lng, 7)
    clat /= (6.0 * area)
    clng /= (6.0 * area)
    return round(clat, 7), round(clng, 7)


@login_required
@role_required('supervisor')
@require_POST
def save_parking_zone(request):
    try:
        data = json.loads(request.body)
        pts = data.get('boundary', [])
        center_lat, center_lng = _calc_center(pts)
        zone = ParkingZone.objects.create(
            name=data.get('name', '新停车区域'),
            boundary=json.dumps(pts),
            capacity=data.get('capacity', 0),
            region=data.get('region', ''),
            center_lat=center_lat,
            center_lng=center_lng,
            created_by=request.user,
        )
        return JsonResponse({'success': True, 'id': zone.id, 'center_lat': center_lat, 'center_lng': center_lng})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@role_required('supervisor')
@require_POST
def rename_parking_zone(request, pk):
    try:
        data = json.loads(request.body)
        name = data.get('name', '').strip()
        if not name:
            return JsonResponse({'success': False, 'error': '名称不能为空'}, status=400)
        zone = get_object_or_404(ParkingZone, pk=pk)
        zone.name = name
        zone.save(update_fields=['name'])
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@role_required('operations')
def bike_list(request):
    qs = Bike.objects.select_related('parking_zone')
    bike_no = request.GET.get('bike_no', '')
    status = request.GET.get('status', '')
    region = request.GET.get('region', '')
    if bike_no:
        qs = qs.filter(bike_no__icontains=bike_no)
    if status:
        qs = qs.filter(status=status)
    if region:
        qs = qs.filter(parking_zone__region__icontains=region) | qs.filter(parking_zone__isnull=True, region__icontains=region)
    paginator = Paginator(qs.order_by('-created_at'), 15)
    page = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'bikes/list.html', {
        'page': page, 'bike_no': bike_no, 'status': status, 'region': region,
        'status_choices': Bike.STATUS_CHOICES,
    })


@login_required
@role_required('operations')
def bike_add(request):
    if request.method == 'POST':
        form = BikeForm(request.POST)
        if form.is_valid():
            bike = form.save(commit=False)
            if not bike.latitude:
                bike.latitude = 0
            if not bike.longitude:
                bike.longitude = 0
            bike.save()
            messages.success(request, '单车添加成功')
            return redirect('bikes:list')
    else:
        form = BikeForm()
    return render(request, 'bikes/form.html', {'form': form, 'title': '添加单车'})


@login_required
@role_required('operations')
def bike_edit(request, pk):
    bike = get_object_or_404(Bike, pk=pk)
    if request.method == 'POST':
        form = BikeForm(request.POST, instance=bike)
        if form.is_valid():
            updated_bike = form.save(commit=False)
            if updated_bike.parking_zone:
                updated_bike.region = updated_bike.parking_zone.region
            updated_bike.save()
            messages.success(request, '单车信息已更新')
            return redirect('bikes:list')
    else:
        form = BikeForm(instance=bike)
    return render(request, 'bikes/form.html', {'form': form, 'title': '编辑单车', 'bike': bike})


@login_required
@role_required('operations')
@require_POST
def bike_delete(request, pk):
    bike = get_object_or_404(Bike, pk=pk)
    bike.delete()
    messages.success(request, '单车已删除')
    return redirect('bikes:list')


@login_required
@role_required('operations')
def bike_locate(request, pk):
    bike = get_object_or_404(Bike, pk=pk)
    return render(request, 'bikes/locate.html', {'bike': bike})


@login_required
@role_required('operations')
@require_POST
def bike_locate_update(request, pk):
    bike = get_object_or_404(Bike, pk=pk)
    try:
        data = json.loads(request.body)
        lat = float(data['lat'])
        lng = float(data['lng'])
    except (KeyError, ValueError, TypeError):
        return JsonResponse({'success': False, 'error': '坐标无效'}, status=400)

    def point_in_polygon(lat, lng, boundary_json):
        try:
            pts = json.loads(boundary_json)
        except (ValueError, TypeError):
            return False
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

    matched_zone = None
    for zone in ParkingZone.objects.filter(status='active').exclude(boundary=''):
        if point_in_polygon(lat, lng, zone.boundary):
            matched_zone = zone
            break

    bike.latitude = round(lat, 7)
    bike.longitude = round(lng, 7)
    if matched_zone:
        bike.parking_zone = matched_zone
        bike.region = matched_zone.region
    bike.save(update_fields=['latitude', 'longitude', 'parking_zone', 'region'])

    return JsonResponse({
        'success': True,
        'zone_name': matched_zone.name if matched_zone else None,
        'region': matched_zone.region if matched_zone else None,
    })


@login_required
@role_required("supervisor", "operations")
def zone_list(request):
    q = request.GET.get("q", "").strip()
    qs = ParkingZone.objects.all().order_by("-created_at")
    if q:
        qs = qs.filter(name__icontains=q)
    # 对有边界但缺失中心坐标的记录，补全中心坐标（仅在缺失时写库）
    for zone in qs.filter(boundary__gt='', center_lat__isnull=True):
        _fill_center_from_boundary(zone)
        zone.save(update_fields=['center_lat', 'center_lng'])
    paginator = Paginator(qs, 15)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "bikes/zone_list.html", {"page": page, "q": q})


def _fill_center_from_boundary(zone):
    """若 zone 有 boundary，则用质心公式计算并填充中心坐标"""
    if not zone.boundary:
        return
    try:
        pts = json.loads(zone.boundary)
        lat, lng = _calc_center(pts)
        if lat is not None:
            zone.center_lat = lat
            zone.center_lng = lng
    except (ValueError, TypeError):
        pass


@login_required
@role_required("supervisor", "operations")
def zone_add(request):
    if request.method == "POST":
        form = ParkingZoneEditForm(request.POST)
        if form.is_valid():
            zone = form.save(commit=False)
            zone.created_by = request.user
            _fill_center_from_boundary(zone)
            zone.save()
            messages.success(request, "停放点已创建")
            return redirect("bikes:zone_list")
    else:
        form = ParkingZoneEditForm()
    return render(request, "bikes/zone_form.html", {"form": form, "action": "新增停放点"})


@login_required
@role_required("supervisor", "operations")
def zone_edit(request, pk):
    zone = get_object_or_404(ParkingZone, pk=pk)
    if request.method == "POST":
        form = ParkingZoneEditForm(request.POST, instance=zone)
        if form.is_valid():
            zone = form.save(commit=False)
            _fill_center_from_boundary(zone)
            zone.save()
            messages.success(request, "停放点已更新")
            return redirect("bikes:zone_list")
    else:
        form = ParkingZoneEditForm(instance=zone)
    return render(request, "bikes/zone_form.html", {"form": form, "action": "编辑停放点", "zone": zone})


@login_required
@role_required("supervisor", "operations")
@require_POST
def zone_delete(request, pk):
    zone = get_object_or_404(ParkingZone, pk=pk)
    zone.delete()
    messages.success(request, "停放点已删除")
    return redirect("bikes:zone_list")
