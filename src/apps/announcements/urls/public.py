from django.urls import path

from apps.announcements.views.announcement import (
    announcement_detail,
)


app_name = "announcements"

urlpatterns = [
    path(
        "<int:announcement_id>/",
        announcement_detail,
        name="detail",
    ),
]