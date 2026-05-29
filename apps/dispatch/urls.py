from django.urls import path
from . import views

app_name = "dispatch"

urlpatterns = [
    path("list/", views.dispatch_list, name="list"),
    path("add/", views.dispatch_add, name="add"),
    path("<int:pk>/detail/", views.dispatch_detail, name="detail"),
    path("<int:pk>/edit/", views.dispatch_edit, name="edit"),
    path("<int:pk>/delete/", views.dispatch_delete, name="delete"),
    path("<int:pk>/auto-assign/", views.dispatch_auto_assign, name="auto_assign"),
    path("<int:pk>/start/", views.dispatch_start, name="start"),
    path("<int:pk>/accept/", views.dispatch_accept, name="accept"),
    path("<int:pk>/urge/", views.dispatch_urge, name="urge"),
    path("<int:pk>/transfer/", views.dispatch_transfer, name="transfer"),
    path("<int:pk>/archive/", views.dispatch_archive, name="archive"),
    path("<int:pk>/route/", views.dispatch_route, name="route"),
    path("staff-map/", views.staff_map, name="staff_map"),
]
