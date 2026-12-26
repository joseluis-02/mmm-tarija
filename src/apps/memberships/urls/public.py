from django.urls import path

from apps.memberships.views import (
    membership_request,
    membership_status,
)


app_name = "memberships"

urlpatterns = [
    path(
        "request/",
        membership_request,
        name="request",
    ),
    path(
        "status/",
        membership_status,
        name="status",
    ),
]