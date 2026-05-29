from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from apps.accounts.decorators import role_required
from .models import ViolationRecord


@login_required
@role_required('user')
def violation_list(request):
    qs = ViolationRecord.objects.filter(user=request.user).select_related('bike')
    status = request.GET.get('status', '')
    violation_type = request.GET.get('violation_type', '')
    if status:
        qs = qs.filter(status=status)
    if violation_type:
        qs = qs.filter(violation_type=violation_type)
    paginator = Paginator(qs, 15)
    page = paginator.get_page(request.GET.get('page', 1))
    return render(request, 'violations/list.html', {
        'page': page, 'status': status, 'violation_type': violation_type,
        'status_choices': ViolationRecord.STATUS_CHOICES,
        'type_choices': ViolationRecord.TYPE_CHOICES,
    })
