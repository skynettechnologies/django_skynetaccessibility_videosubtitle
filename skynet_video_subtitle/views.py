import json

from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import NoReverseMatch, reverse
from django.utils.decorators import method_decorator
from django.views import View

from .constants import get_config


@method_decorator(staff_member_required, name="dispatch")
class VideoSubtitleDashboardView(View):


    template_name = "skynet_video_subtitle/dashboard.html"
    http_method_names = ["get"]

    def get(self, request, *args, **kwargs):
        user = request.user
        user_name = user.get_full_name() or user.get_username() if user.is_authenticated else ""
        user_email = getattr(user, "email", "") or ""

        config = get_config()
        client_config = {
            "siteOrigin": config["SITE_ORIGIN"],
            "platform": config["PLATFORM"],
            "userName": user_name,
            "userEmail": user_email,
        }

        context = {
            "config": config,
            "client_config_json": json.dumps(client_config),
            "back_url": self._resolve_back_url(request),
        }
        return render(request, self.template_name, context)

    @staticmethod
    def _resolve_back_url(request):
        """
        Where the header's "Back" link should point. Prefers the page the
        user actually came from (e.g. the admin changelist that launched
        this dashboard - see admin.py's VideoSubtitleLauncherAdmin), falling
        back to the Django admin index, and finally to "/" if django.contrib
        .admin isn't installed at all - so the link is never dead.

        Only trusts Referer when it points back at this same host: the
        header is client-supplied and could otherwise be used to steer the
        "Back" link at an arbitrary external URL.
        """
        referer = request.META.get("HTTP_REFERER")
        if referer:
            from urllib.parse import urlsplit

            current = urlsplit(request.build_absolute_uri("/"))
            candidate = urlsplit(referer)
            same_origin = (
                candidate.scheme == current.scheme
                and candidate.netloc == current.netloc
            )
            if same_origin and referer != request.build_absolute_uri():
                return referer
        try:
            return reverse("admin:index")
        except NoReverseMatch:
            return "/"


@staff_member_required
def config_json(request):
  
    return JsonResponse(get_config())
