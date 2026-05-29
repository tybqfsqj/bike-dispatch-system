from django.urls import path
from . import views

app_name = "bikes"

urlpatterns = [
    path("map/", views.bike_map, name="map"),
    path("parking-zones/", views.parking_zones_map, name="parking_zones"),
    path("parking-zones/save/", views.save_parking_zone, name="save_zone"),
    path("parking-zones/<int:pk>/rename/", views.rename_parking_zone, name="rename_zone"),
    path("zones/", views.zone_list, name="zone_list"),
    path("zones/add/", views.zone_add, name="zone_add"),
    path("zones/<int:pk>/edit/", views.zone_edit, name="zone_edit"),
    path("zones/<int:pk>/delete/", views.zone_delete, name="zone_delete"),
    path("list/", views.bike_list, name="list"),
    path("add/", views.bike_add, name="add"),
    path("<int:pk>/edit/", views.bike_edit, name="edit"),
    path("<int:pk>/delete/", views.bike_delete, name="delete"),
    path("<int:pk>/locate/", views.bike_locate, name="locate"),
    path("<int:pk>/locate/update/", views.bike_locate_update, name="locate_update"),
]
