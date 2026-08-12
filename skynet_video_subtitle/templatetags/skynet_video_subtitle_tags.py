from django import template
from django.urls import reverse

register = template.Library()


@register.inclusion_tag("skynet_video_subtitle/_launcher.html", takes_context=True)
def skynet_video_subtitle_launcher(context, style="tile"):
    """
    Drop this into any existing addon/plugin listing page to get a
    "SkynetAccessibility Video-Subtitle" entry that opens the dashboard
    when clicked - same idea as the reference PHP `index.php` acting as a
    single click-through launch target.

    Usage:
        {% load skynet_video_subtitle_tags %}
        {% skynet_video_subtitle_launcher %}          {# card/tile style #}
        {% skynet_video_subtitle_launcher style="link" %}   {# plain link/list-item style #}
    """
    request = context.get("request")
    url = reverse("skynet_video_subtitle:dashboard")
    return {
        "url": url,
        "style": style if style in ("tile", "link") else "tile",
        "request": request,
    }
