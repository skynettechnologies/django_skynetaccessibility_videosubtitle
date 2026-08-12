"""
Injects the Skynet Video Subtitle widget script tag before </body> on every
HTML page, matching the "Script Inject" requirement from
API_And_Platform_Development_Video_Subtitle.docx:

    <script id='aioa-adavs' defer
        src='https://devada.skynettechnologies.com/accessibility/js/video-subtitle/video-subtitle-widget.js'>
    </script>

This follows the same response-rewriting approach used for the other Skynet
plugin ports (e.g. the Open edX/Tutor middleware), rather than trying to hook
every individual template, since Django projects can render HTML from many
different template engines.
"""
import re

from django.utils.deprecation import MiddlewareMixin

from .constants import get_config

_BODY_CLOSE_RE = re.compile(rb"</body>", re.IGNORECASE)

# Never inject on the admin or static/media paths - the widget is a
# front-end-visitor-facing feature only. The plugin's own dashboard is
# excluded below by its resolved app_name, so it works regardless of which
# URL prefix a project mounts skynet_video_subtitle.urls under.
_EXCLUDED_PREFIXES = ("/admin/", "/static/", "/media/")


class VideoSubtitleWidgetInjectionMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        path = request.path or ""

        if any(path.startswith(prefix) for prefix in _EXCLUDED_PREFIXES):
            return response

        resolver_match = getattr(request, "resolver_match", None)
        if resolver_match and resolver_match.app_name == "skynet_video_subtitle":
            return response

        content_type = response.get("Content-Type", "")
        if "text/html" not in content_type:
            return response

        # Streamed responses can't be safely rewritten here.
        if getattr(response, "streaming", False):
            return response

        # TemplateResponse / SimpleTemplateResponse (returned by Django's
        # generic class-based views, DRF, etc.) defer rendering - Django
        # doesn't actually render them until after every middleware's
        # process_response has run. Touching .content here would raise
        # ContentNotRenderedError. Defer the rewrite with a post-render
        # callback instead of rewriting now; for already-rendered
        # HttpResponse objects (e.g. from django.shortcuts.render), this
        # runs immediately.
        if hasattr(response, "render") and callable(response.render) and not getattr(
            response, "is_rendered", True
        ):
            response.add_post_render_callback(self._inject)
            return response

        self._inject(response)
        return response

    def _inject(self, response):
        # If something upstream (e.g. GZipMiddleware) already compressed the
        # body, rewriting raw bytes would corrupt it rather than just no-op.
        # Make sure this middleware is listed AFTER GZipMiddleware (further
        # down) in settings.MIDDLEWARE so this middleware's process_response
        # runs first, before compression happens.
        if response.get("Content-Encoding"):
            return response

        if not response.content or b"</body>" not in response.content:
            return response

        # Idempotency guard - never inject twice.
        config = get_config()
        script_id = config["WIDGET_SCRIPT_ID"].encode()
        if script_id in response.content:
            return response

        script_tag = (
            f'<script id="{config["WIDGET_SCRIPT_ID"]}" defer '
            f'src="{config["WIDGET_SCRIPT_URL"]}"></script></body>'
        ).encode("utf-8")

        new_content = _BODY_CLOSE_RE.sub(script_tag, response.content, count=1)

        response.content = new_content
        if response.get("Content-Length") is not None:
            response["Content-Length"] = str(len(new_content))

        return response
