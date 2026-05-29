from django.conf import settings


SIDEBAR_MAP = {
    'supervisor': 'partials/sidebar_supervisor.html',
    'operations': 'partials/sidebar_operations.html',
    'dispatcher': 'partials/sidebar_dispatcher.html',
    'user': 'partials/sidebar_user.html',
}


def site_context(request):
    ctx = {'BAIDU_MAP_AK': settings.BAIDU_MAP_AK}
    if request.user.is_authenticated:
        ctx['user_role'] = request.user.role
        ctx['sidebar_template'] = SIDEBAR_MAP.get(request.user.role, 'partials/sidebar_user.html')
    return ctx
