from django.urls import path
from . import views

app_name = 'faults'

urlpatterns = [
    path('list/', views.fault_list, name='list'),
    path('map/', views.fault_map, name='map'),
    path('report/', views.fault_report, name='report'),
]
