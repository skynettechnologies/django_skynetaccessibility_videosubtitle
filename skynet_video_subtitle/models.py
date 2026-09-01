from django.db import models


class VideoSubtitleLauncher(models.Model):
    """
    Table-less launcher entry so "SkynetAccessibility Video-Subtitle" still
    shows up as a single clickable item on the Django admin index (see
    admin.py) - the same launcher pattern used before Phase 2, just no
    longer backed by a registration table.

    Phase 2 removed SkynetVideoSubtitleRegistration (the per-domain
    registration/token record) and the server-side registration flow in
    services.py entirely: registration now happens once per page load,
    client-side, via VideoApi.getStart() in
    static/skynet_video_subtitle/js/api.js - see views.py for what the
    dashboard view does instead. There is nothing left to persist
    server-side, so this model carries no fields and is `managed = False`:
    Django still needs a real model class to register with the admin site,
    but no database table is created or migrated for it.
    """

    class Meta:
        managed = False
        verbose_name = "SkynetAccessibility Video-Subtitle"
        verbose_name_plural = "SkynetAccessibility Video-Subtitle"
