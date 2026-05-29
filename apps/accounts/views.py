import random
import string
import io
from PIL import Image, ImageDraw, ImageFont
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .forms import LoginForm, RegisterForm, ProfileForm, UserAddForm, UserEditForm
from .models import User
from .decorators import role_required
from .sms import send_sms_code, verify_sms_code


def captcha_image(request):
    chars = random.choices(string.ascii_uppercase + string.digits, k=4)
    code = "".join(chars)
    request.session["captcha"] = code.lower()

    img = Image.new("RGB", (100, 36), color=(240, 240, 240))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except Exception:
        font = ImageFont.load_default()

    for i, ch in enumerate(chars):
        x = 8 + i * 22 + random.randint(-2, 2)
        y = random.randint(2, 8)
        draw.text((x, y), ch, fill=(random.randint(30, 120), random.randint(30, 120), random.randint(30, 120)), font=font)

    # 干扰线
    for _ in range(4):
        x1, y1 = random.randint(0, 100), random.randint(0, 36)
        x2, y2 = random.randint(0, 100), random.randint(0, 36)
        draw.line([(x1, y1), (x2, y2)], fill=(180, 180, 180), width=1)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return HttpResponse(buf.getvalue(), content_type="image/png")


def login_view(request):
    if request.user.is_authenticated:
        if request.user.role == User.ROLE_SUPERVISOR:
            return redirect("stats:regional_count")
        if request.user.role == User.ROLE_USER:
            return redirect("stats:usage_duration")
        if request.user.role == User.ROLE_OPERATIONS:
            return redirect("stats:dispatch_stats")
        if request.user.role == User.ROLE_DISPATCHER:
            return redirect("dispatch:list")
        return redirect("dashboard")
    if request.method == "POST":
        input_code = request.POST.get("captcha", "").strip().lower()
        session_code = request.session.get("captcha", "")
        if not input_code or input_code != session_code:
            messages.error(request, "验证码错误")
            return render(request, "accounts/login.html", {"form": LoginForm()})
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.role == User.ROLE_SUPERVISOR:
                return redirect("stats:regional_count")
            if user.role == User.ROLE_USER:
                return redirect("stats:usage_duration")
            if user.role == User.ROLE_OPERATIONS:
                return redirect("stats:dispatch_stats")
            if user.role == User.ROLE_DISPATCHER:
                return redirect("dispatch:list")
            return redirect("dashboard")
        else:
            messages.error(request, "用户名或密码错误")
    else:
        form = LoginForm()
    return render(request, "accounts/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("accounts:login")


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data.get("phone")
            code = request.POST.get("sms_code", "").strip()
            if not phone:
                form.add_error("phone", "请填写手机号")
            elif not verify_sms_code(phone, code):
                form.add_error(None, "验证码错误或已过期")
            else:
                form.save()
                messages.success(request, "注册成功，请登录")
                return redirect("accounts:login")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


@require_POST
def api_send_sms(request):
    import re
    from django.conf import settings
    phone = request.POST.get("phone", "").strip()
    if not re.match(r'^1[3-9]\d{9}$', phone):
        return JsonResponse({"ok": False, "msg": "手机号格式不正确"})
    if User.objects.filter(phone=phone).exists():
        return JsonResponse({"ok": False, "msg": "该手机号已被注册"})
    ok, msg, dev_code = send_sms_code(phone)
    resp = {"ok": ok, "msg": msg}
    if ok and dev_code and settings.DEBUG:
        resp["dev_code"] = dev_code
    return JsonResponse(resp)


@login_required
def profile_view(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "个人信息已更新")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "accounts/profile.html", {"form": form})


@role_required("supervisor")
def user_list(request):
    q = request.GET.get("q", "").strip()
    role = request.GET.get("role", "")
    qs = User.objects.all().order_by("-date_joined")
    if q:
        qs = qs.filter(Q(username__icontains=q) | Q(real_name__icontains=q) | Q(phone__icontains=q))
    if role:
        qs = qs.filter(role=role)
    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "accounts/user_list.html", {
        "page": page, "q": q, "role": role,
        "role_choices": User.ROLE_CHOICES,
    })


@role_required("supervisor")
def user_add(request):
    if request.method == "POST":
        form = UserAddForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "用户创建成功")
            return redirect("accounts:user_list")
    else:
        form = UserAddForm()
    return render(request, "accounts/user_form.html", {"form": form, "action": "新增用户"})


@role_required("supervisor")
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = UserEditForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "用户信息已更新")
            return redirect("accounts:user_list")
    else:
        form = UserEditForm(instance=user)
    return render(request, "accounts/user_form.html", {"form": form, "action": "编辑用户", "edit_user": user})


@role_required("supervisor")
@require_POST
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        messages.error(request, "不能删除自己")
    else:
        user.delete()
        messages.success(request, "用户已删除")
    return redirect("accounts:user_list")


@role_required("supervisor")
@require_POST
def user_toggle(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user == request.user:
        return JsonResponse({"ok": False, "msg": "不能禁用自己"})
    user.is_active = not user.is_active
    user.save(update_fields=["is_active"])
    return JsonResponse({"ok": True, "active": user.is_active})


@login_required
@require_POST
def api_update_location(request):
    try:
        lat = float(request.POST.get("lat"))
        lng = float(request.POST.get("lng"))
    except (TypeError, ValueError):
        return JsonResponse({"ok": False})
    request.user.last_lat = lat
    request.user.last_lng = lng
    request.user.last_location_at = timezone.now()
    request.user.save(update_fields=["last_lat", "last_lng", "last_location_at"])
    return JsonResponse({"ok": True})


@role_required("supervisor", "operations", "dispatcher")
def api_staff_locations(request):
    users = User.objects.filter(
        role__in=[User.ROLE_DISPATCHER, User.ROLE_OPERATIONS],
        is_active=True,
        last_lat__isnull=False,
        last_lng__isnull=False,
    )
    data = []
    for u in users:
        data.append({
            "id": u.pk,
            "name": u.real_name or u.username,
            "role": u.get_role_display_name(),
            "role_key": u.role,
            "lat": float(u.last_lat),
            "lng": float(u.last_lng),
            "online": u.is_online(),
            "last_seen": u.last_location_at.strftime("%Y-%m-%d %H:%M:%S") if u.last_location_at else "未知",
        })
    return JsonResponse({"staff": data})
