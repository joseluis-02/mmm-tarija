
from django.urls import path

from apps.pages.views.home import home_view
from apps.pages.views import church_list
from apps.pages.views.seo import (
    robots_txt_view,
    sitemap_xml_view,
)


app_name = "pages"

urlpatterns = [
    path(
        "", 
        home_view, 
        name="home"
    ),
    path(
        "churches/",
        church_list,
        name="churches",
    ),
    path(
        "robots.txt",
        robots_txt_view,
        name="robots_txt",
    ),
    path(
        "sitemap.xml",
        sitemap_xml_view,
        name="sitemap_xml",
    ),
]
