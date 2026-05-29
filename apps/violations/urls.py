from django.urls import path
from . import views

app_name = 'violations'

urlpatterns = [
    path('list/', views.violation_list, name='list'),
]
