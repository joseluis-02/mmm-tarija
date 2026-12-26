
from django.contrib import admin
from django.urls import path, include

from apps.users.views.authentication import login_view


urlpatterns = [
    # Utilizar el login OTP institucional para Django Admin.
    path("admin/login/", login_view, name="admin_login"),

    path("admin/", admin.site.urls),

    path(
        "",
        include("apps.pages.urls.public"),
    ),
    path(
        "accounts/",
        include("apps.users.urls"),
    ),
    path(
        "memberships/",
        include("apps.memberships.urls.public"),
    ),
    path(
        "announcements/",
        include("apps.announcements.urls.public"),
    ),
]
