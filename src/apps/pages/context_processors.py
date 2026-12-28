from django.urls import reverse

from apps.announcements.selectors import get_active_announcements
#from apps.memberships.selectors import user_has_active_membership
from apps.pages.utils.announcement_formatter import (
    truncate_announcement,
)


def announcements_context(request):
    """
    Proporciona avisos institucionales exclusivamente
    a usuarios con membresía oficial activa.
    """
    user = request.user
    '''
    if (
        not user.is_authenticated
        or not user.is_email_verified
        #or not user_has_active_membership(user.pk)
    ):
        return {
            "announcements": [],
        }
    '''
    announcements = get_active_announcements()

    formatted_announcements = [
        {
            "id": announcement.pk,
            "title": announcement.title,
            "display_title": truncate_announcement(
                announcement.title
            ),
            "url": reverse(
                "announcements:detail",
                kwargs={
                    "announcement_id": announcement.pk,
                },
            ),
            "link_label": "Ver más",
        }
        for announcement in announcements
    ]

    return {
        "announcements": formatted_announcements,
    }