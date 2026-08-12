from django.db import models


class SkynetVideoSubtitleRegistration(models.Model):
    """
    One row per domain. Acts as the DB-backed equivalent of the flag-file
    pattern used in the other Skynet plugin ports (Shopyo / TurboGears /
    Misago): the domain is only ever marked `is_registered=True` after the
    `get-start` API call returns HTTP 200 with a token. A failed or
    rate-limited (429) response NEVER sets the flag, so the app safely
    retries registration on the next request instead of getting stuck
    "successfully" un-registered.
    """

    domain = models.CharField(max_length=255, unique=True, db_index=True)
    adon_token = models.CharField(max_length=255, blank=True, default="")
    adon_link = models.CharField(max_length=1024, blank=True, default="")
    is_registered = models.BooleanField(default=False)
    last_error = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Skynet Video Subtitle Registration"
        verbose_name_plural = "Skynet Video Subtitle Registrations"

    def __str__(self):
        status = "registered" if self.is_registered else "pending"
        return f"{self.domain} ({status})"


class VideoSubtitleLauncher(SkynetVideoSubtitleRegistration):
    """
    Proxy model with no new table/fields - it exists purely so that
    "SkynetAccessibility Video-Subtitle" can appear as its own clickable
    entry in the Django admin index (grouped under this app), matching how
    the reference `index.php` acts as the single click-through launch
    target for the dashboard UI. See admin.py:
    VideoSubtitleLauncherAdmin.changelist_view for the actual redirect.
    """

    class Meta:
        proxy = True
        verbose_name = "SkynetAccessibility Video-Subtitle"
        verbose_name_plural = "SkynetAccessibility Video-Subtitle"
