
from django.conf import settings

_DEFAULTS = {
    # staging: https://stagingada.skynettechnologies.us
    # production: https://ada.skynettechnologies.us
    "SITE_ORIGIN": "https://ada.skynettechnologies.us",
    "PLATFORM": "Django",
    # Widget script injected before </body> on every front-end page.
    "WIDGET_SCRIPT_URL": "https://www.skynettechnologies.com/accessibility/js/video-subtitle/video-subtitle-widget.js",
    "WIDGET_SCRIPT_ID": "aioa-adavs",
}


def get_config():
    user_config = getattr(settings, "SKYNET_VIDEO_SUBTITLE", {})
    config = {**_DEFAULTS, **user_config}

    origin = config["SITE_ORIGIN"].rstrip("/")
    config.update(
        {
            "SITE_ORIGIN": origin,
            # Video list / pages / decorative-toggle / add-page / scan /
            # remediation endpoints all share this base.
            "VIDEO_BASE_URL": origin + "/api/website-video",
            # Packages and registration live under a different prefix on the
            # same origin.
            "PACKAGES_URL": origin + "/api/video-subtitle/packages",
            "GET_START_URL": origin + "/api/video-subtitle/get-start",
        }
    )
    return config
