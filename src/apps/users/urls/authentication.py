from django.urls import path

from apps.users.views.authentication import (
    login_view,
    logout_view,
    verify_otp_view,
)

app_name = "users"

urlpatterns = [
    path(
        "login/",
        login_view,
        name="login",
    ),
    path(
        "verify/",
        verify_otp_view,
        name="verify_otp",
    ),
    path(
        "logout/",
        logout_view,
        name="logout",
    ),
]