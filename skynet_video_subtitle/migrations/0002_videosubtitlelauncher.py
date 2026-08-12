from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("skynet_video_subtitle", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="VideoSubtitleLauncher",
            fields=[],
            options={
                "verbose_name": "SkynetAccessibility Video-Subtitle",
                "verbose_name_plural": "SkynetAccessibility Video-Subtitle",
                "proxy": True,
                "indexes": [],
                "constraints": [],
            },
            bases=("skynet_video_subtitle.skynetvideosubtitleregistration",),
        ),
    ]
