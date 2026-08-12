from django.urls import path

from . import views

app_name = "skynet_video_subtitle"

urlpatterns = [
    path("", views.VideoSubtitleDashboardView.as_view(), name="dashboard"),
    path("config.json", views.config_json, name="config_json"),
]
