from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views import View

from .constants import get_config
from .services import ensure_domain_registered


@method_decorator(staff_member_required, name="dispatch")
class VideoSubtitleDashboardView(View):
    """
    Equivalent of ToolController::chatSettingsAction() / mainAction() in the
    TYPO3 reference implementation. Renders the analytics / video-library
    dashboard shell; all video/plan/language data is then fetched client
    side by static/skynet_video_subtitle/js/custom.js, exactly like the
    TYPO3 version.
    """

    template_name = "skynet_video_subtitle/dashboard.html"

    def get(self, request, *args, **kwargs):
        domain = request.get_host().split(":")[0]
        user = request.user

        user_name = ""
        user_email = ""
        if user.is_authenticated:
            user_name = user.get_full_name() or user.get_username()
            user_email = getattr(user, "email", "") or ""

        # Fire-and-forget style: cheap no-op once the domain is registered.
        registration = ensure_domain_registered(domain, name=user_name, email=user_email)

        config = get_config()

        context = {
            "domain": domain,
            "user_name": user_name,
            "user_email": user_email,
            "config": config,
            "is_registered": registration.is_registered,
        }
        return render(request, self.template_name, context)


@staff_member_required
def config_json(request):
    """
    Small JSON endpoint exposing the resolved API config, in case a
    front-end integration needs it outside of the dashboard template
    (e.g. a React/Vue embed). Mirrors the constants the TYPO3
    ConstantClass::main() would hand to the view.
    """
    return JsonResponse(get_config())
