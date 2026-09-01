from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse

from .models import VideoSubtitleLauncher

# Phase 2: registration is no longer tracked server-side at all (see
# models.py / views.py) - there is no per-domain registration record to
# deliberately keep out of the admin anymore. Only the single
# "SkynetAccessibility Video-Subtitle" launcher below appears in the admin
# index, same as before.


@admin.register(VideoSubtitleLauncher)
class VideoSubtitleLauncherAdmin(admin.ModelAdmin):
    """
    Makes "SkynetAccessibility Video-Subtitle" show up as a clickable entry
    on the Django admin index (/admin/). Clicking it (the "Add"/"Change"
    links Django normally renders for a model) redirects straight to the
    analytics dashboard - equivalent to how the TYPO3 backend module entry
    or the PHP `index.php` launch link opens the video subtitle UI.
    """

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_staff

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_add_permission(self, request):
        # Django only renders a clickable model link on the admin index if
        # at least one of add/change/view permission is granted, and only
        # shows an "Add" shortcut when add permission is True. We don't
        # want an actual "add" form - clicking through always redirects.
        return False

    def changelist_view(self, request, extra_context=None):
        return redirect(reverse("skynet_video_subtitle:dashboard"))
