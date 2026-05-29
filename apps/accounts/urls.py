from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register_view, name="register"),
    path("profile/", views.profile_view, name="profile"),
    path("manage/list/", views.user_list, name="user_list"),
    path("manage/add/", views.user_add, name="user_add"),
    path("manage/<int:pk>/edit/", views.user_edit, name="user_edit"),
    path("manage/<int:pk>/delete/", views.user_delete, name="user_delete"),
    path("manage/<int:pk>/toggle/", views.user_toggle, name="user_toggle"),
    path("captcha/", views.captcha_image, name="captcha"),
    path("api/send-sms/", views.api_send_sms, name="api_send_sms"),
    path("api/location/", views.api_update_location, name="api_update_location"),
    path("api/staff-locations/", views.api_staff_locations, name="api_staff_locations"),
]
