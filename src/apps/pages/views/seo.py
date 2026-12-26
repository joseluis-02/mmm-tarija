
from django.http import HttpResponse
from django.urls import reverse
from xml.etree.ElementTree import Element, SubElement, tostring


def robots_txt_view(request):
    """Define las reglas de rastreo para los motores de búsqueda."""

    content = """\
User-agent: *
Allow: /

Disallow: /admin/
Disallow: /accounts/
Disallow: /memberships/
Disallow: /announcements/

Sitemap: https://mmmtarija.com/sitemap.xml
"""

    return HttpResponse(
        content,
        content_type="text/plain; charset=utf-8",
    )


def sitemap_xml_view(request):
    """Genera el sitemap XML de las páginas públicas."""

    namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"

    urlset = Element(
        "urlset",
        xmlns=namespace,
    )

    public_pages = [
        ("pages:home", "1.0", "weekly"),
        ("pages:churches", "0.8", "monthly"),
    ]

    for route_name, priority, change_frequency in public_pages:
        url_element = SubElement(
            urlset,
            "url",
        )

        SubElement(
            url_element,
            "loc",
        ).text = request.build_absolute_uri(
            reverse(route_name)
        )

        SubElement(
            url_element,
            "changefreq",
        ).text = change_frequency

        SubElement(
            url_element,
            "priority",
        ).text = priority

    xml_content = tostring(
        urlset,
        encoding="utf-8",
        xml_declaration=True,
    )

    return HttpResponse(
        xml_content,
        content_type="application/xml; charset=utf-8",
    )
