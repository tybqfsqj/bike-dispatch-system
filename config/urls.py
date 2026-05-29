from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('bikes/', include('apps.bikes.urls', namespace='bikes')),
    path('dispatch/', include('apps.dispatch.urls', namespace='dispatch')),
    path('faults/', include('apps.faults.urls', namespace='faults')),
    path('appeals/', include('apps.appeals.urls', namespace='appeals')),
    path('violations/', include('apps.violations.urls', namespace='violations')),
    path('api/', include('apps.api.urls', namespace='api')),
    path('stats/', include('apps.stats.urls', namespace='stats')),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('', RedirectView.as_view(url='/dashboard/')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
