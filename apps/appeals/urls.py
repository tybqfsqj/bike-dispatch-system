from django.urls import path
from . import views

app_name = 'appeals'

urlpatterns = [
    path('list/', views.appeal_list, name='list'),
    path('submit/<int:violation_pk>/', views.submit_appeal, name='submit'),
    path('<int:pk>/review/', views.appeal_review, name='review'),
]
