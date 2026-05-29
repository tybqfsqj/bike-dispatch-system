from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from apps.accounts.decorators import role_required
from apps.violations.models import ViolationRecord
from .models import Appeal
from .forms import AppealForm, AppealReviewForm


@login_required
@role_required('supervisor', 'user')
def appeal_list(request):
    if request.user.role == 'supervisor':
        qs = Appeal.objects.select_related('appellant', 'violation')
    else:
        qs = Appeal.objects.filter(appellant=request.user).select_related('violation')
    status = request.GET.get('status', '')
    if status:
        qs = qs.filter(status=status)
    paginator = Paginator(qs, 15)
    page = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'appeals/list.html', {
        'page': page, 'status': status,
        'status_choices': Appeal.STATUS_CHOICES,
    })

# 用户提交申诉，同时将违规记录状态改为 appealed
@login_required
@role_required('user')
def submit_appeal(request, violation_pk):
    violation = get_object_or_404(ViolationRecord, pk=violation_pk, user=request.user)
    if violation.status != ViolationRecord.STATUS_ACTIVE:
        messages.error(request, '该违规记录不可申诉')
        return redirect('violations:list')
    if hasattr(violation, 'appeal'):
        messages.error(request, '已提交过申诉')
        return redirect('appeals:list')
    if request.method == 'POST':
        form = AppealForm(request.POST, request.FILES)
        if form.is_valid():
            appeal = form.save(commit=False)
            appeal.violation = violation
            appeal.appellant = request.user
            appeal.save()
            violation.status = ViolationRecord.STATUS_APPEALED
            violation.save(update_fields=['status'])
            messages.success(request, '申诉已提交，等待审核')
            return redirect('appeals:list')
    else:
        form = AppealForm()
    return render(request, 'appeals/submit.html', {'form': form, 'violation': violation})

# 主管审核，审核通过则违规状态改为 overturned（撤销），驳回则改为 upheld（维持）
@login_required
@role_required('supervisor')
def appeal_review(request, pk):
    appeal = get_object_or_404(Appeal, pk=pk)
    if request.method == 'POST':
        form = AppealReviewForm(request.POST, instance=appeal)
        if form.is_valid():
            a = form.save(commit=False)
            a.reviewed_by = request.user
            a.reviewed_at = timezone.now()
            a.save()
            if a.status == Appeal.STATUS_APPROVED:
                a.violation.status = ViolationRecord.STATUS_OVERTURNED
            elif a.status == Appeal.STATUS_REJECTED:
                a.violation.status = ViolationRecord.STATUS_UPHELD
            a.violation.save(update_fields=['status'])
            messages.success(request, '审核完成')
            return redirect('appeals:list')
    else:
        form = AppealReviewForm(instance=appeal)
    return render(request, 'appeals/review.html', {'form': form, 'appeal': appeal})
