from django.urls import path
from . import views

app_name = "api"

urlpatterns = [
    path("bikes/", views.bikes_list, name="bikes_list"),
    path("bikes/<int:pk>/", views.bike_detail, name="bike_detail"),
    path("dispatch/", views.dispatch_list_create, name="dispatch_list"),
    path("dispatch/<int:pk>/", views.dispatch_detail_api, name="dispatch_detail"),
    path("dispatch/<int:pk>/assign/", views.dispatch_assign_api, name="dispatch_assign"),
    path("dispatch/<int:pk>/urge/", views.dispatch_urge_api, name="dispatch_urge"),
    path("dispatch/<int:pk>/archive/", views.dispatch_archive_api, name="dispatch_archive"),
    path("faults/", views.faults_list, name="faults_list"),
    path("stats/overview/", views.stats_overview, name="stats_overview"),
]
