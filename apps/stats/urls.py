from django.urls import path
from . import views

app_name = "stats"

urlpatterns = [
    path("usage-duration/", views.usage_duration, name="usage_duration"),
    path("regional-count/", views.regional_count, name="regional_count"),
    path("dispatch-stats/", views.dispatch_stats, name="dispatch_stats"),
    path("efficiency/", views.efficiency_stats, name="efficiency"),
    path("heatmap/", views.heatmap, name="heatmap"),
    path("api/usage-duration/", views.api_usage_duration, name="api_usage_duration"),
    path("api/regional-count/", views.api_regional_count, name="api_regional_count"),
    path("api/trajectory/", views.api_riding_trajectory, name="api_trajectory"),
    path("api/dispatch-stats/", views.api_dispatch_stats, name="api_dispatch_stats"),
    path("api/heatmap/", views.api_heatmap_data, name="api_heatmap"),
    path("api/efficiency/", views.api_efficiency, name="api_efficiency"),
    path("export/dispatch/", views.export_dispatch_excel, name="export_dispatch"),
    path("export/bikes/", views.export_bikes_excel, name="export_bikes"),
    path("export/faults/", views.export_faults_excel, name="export_faults"),
]
