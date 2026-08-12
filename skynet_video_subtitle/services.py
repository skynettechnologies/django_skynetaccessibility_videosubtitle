"""
Server-side helpers for the one-time "Registration API (Installation of App)"
call documented in API_And_Platform_Development_Video_Subtitle.docx:

    POST {API_BASE_URL}video-subtitle/get-start
    form-data: website_url, email, name, manage_by_platform, platform

We do this server-side (instead of only client-side like the TYPO3 JS does)
so registration succeeds even before an admin ever opens the dashboard, and
so we never re-register on every page load. The flag is only persisted on a
verified HTTP 200 + adon_token response, mirroring the flag-file-on-200-only
fix already applied to the other Skynet plugin ports.
"""
import logging

import requests
from django.core.cache import cache

from .constants import get_config
from .models import SkynetVideoSubtitleRegistration

logger = logging.getLogger(__name__)

REGISTER_TIMEOUT = 10  # seconds
CACHE_KEY_PREFIX = "skynet_video_subtitle:registering:"


def ensure_domain_registered(domain, name="", email=""):
    """
    Ensure `domain` is registered with the Skynet Video Subtitle API.
    Safe to call on every request - it's effectively a no-op once the
    domain is already registered (single indexed DB lookup).

    Returns the SkynetVideoSubtitleRegistration instance (may be unregistered
    if the API call failed - callers should check `.is_registered`).
    """
    registration, _ = SkynetVideoSubtitleRegistration.objects.get_or_create(
        domain=domain
    )
    if registration.is_registered:
        return registration

    # Avoid a thundering herd of concurrent requests all firing the
    # registration call for a brand-new domain at the same time.
    cache_key = f"{CACHE_KEY_PREFIX}{domain}"
    if cache.get(cache_key):
        return registration
    cache.set(cache_key, True, timeout=30)

    try:
        _register(domain, registration, name=name, email=email)
    finally:
        cache.delete(cache_key)

    return registration


def _register(domain, registration, name="", email=""):
    config = get_config()
    website_url = f"https://{domain}"

    payload = {
        "website_url": website_url,
        "email": email or "",
        "name": name or "",
        "manage_by_platform": str(config["MANAGE_BY_PLATFORM"]),
        "platform": config["PLATFORM"],
    }

    try:
        response = requests.post(
            config["REGISTER_URL"], data=payload, timeout=REGISTER_TIMEOUT
        )
    except requests.RequestException as exc:
        logger.warning("Skynet video subtitle registration failed for %s: %s", domain, exc)
        registration.last_error = str(exc)
        registration.save(update_fields=["last_error", "updated_at"])
        return

    if response.status_code != 200:
        registration.last_error = f"HTTP {response.status_code}: {response.text[:300]}"
        registration.save(update_fields=["last_error", "updated_at"])
        return

    try:
        data = response.json()
    except ValueError:
        registration.last_error = "Non-JSON response from registration API"
        registration.save(update_fields=["last_error", "updated_at"])
        return

    adon_token = data.get("adon_token") or (data.get("data") or {}).get("adon_token")
    adon_link = data.get("adon_link") or (data.get("data") or {}).get("adon_link")

    if not adon_token:
        # HTTP 200 but no token means the API considered this a non-success;
        # do NOT set is_registered - this is the exact bug class we avoid.
        registration.last_error = f"No adon_token in response: {response.text[:300]}"
        registration.save(update_fields=["last_error", "updated_at"])
        return

    registration.adon_token = adon_token
    registration.adon_link = adon_link or ""
    registration.is_registered = True
    registration.last_error = ""
    registration.save(
        update_fields=[
            "adon_token",
            "adon_link",
            "is_registered",
            "last_error",
            "updated_at",
        ]
    )
    logger.info("Skynet video subtitle registered domain %s", domain)
