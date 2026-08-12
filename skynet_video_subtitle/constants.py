"""
Central constants for the Skynet Accessibility Video Subtitle plugin.

This mirrors the role of the TYPO3 `ConstantClass` referenced by
`ToolController::initializeAction()` — a single place that resolves the
API base URL, endpoints, and the front-end widget script tag so every
view / middleware / template pulls from the same source of truth.

Override any of these via Django settings, e.g.:

    SKYNET_VIDEO_SUBTITLE = {
        "API_BASE_URL": "https://ada.skynettechnologies.us/api/",
        "PLATFORM": "Django",
    }
"""
from django.conf import settings

_DEFAULTS = {
    # Base URL - staging vs production is controlled here only.
    "API_BASE_URL": "https://ada.skynettechnologies.us/api/",
    "PLATFORM": "Django",
    # Widget script injected before </body> on every front-end page.
    "WIDGET_SCRIPT_URL": "https://www.skynettechnologies.com/accessibility/js/video-subtitle/video-subtitle-widget.js",
    "WIDGET_SCRIPT_ID": "aioa-adavs",
    # Whether payments/plan purchase are managed by the platform (Django site)
    # itself rather than directly through Skynet's payment link. 0/1.
    "MANAGE_BY_PLATFORM": 0,
}


def get_config():
    user_config = getattr(settings, "SKYNET_VIDEO_SUBTITLE", {})
    config = {**_DEFAULTS, **user_config}

    base = config["API_BASE_URL"].rstrip("/") + "/"
    config.update(
        {
            "API_BASE_URL": base,
            "REGISTER_URL": base + "video-subtitle/get-start",
            "VIDEOS_URL": base + "video-subtitle/details",
            "PACKAGES_URL": base + "video-subtitle/packages",
            "ACTIVE_LANGUAGES_URL": base + "active-language",
            "SETTINGS_URL": base + "video-subtitle/settings",
            "UPDATE_SETTINGS_URL": base + "video-subtitle/update-settings",
        }
    )
    return config
