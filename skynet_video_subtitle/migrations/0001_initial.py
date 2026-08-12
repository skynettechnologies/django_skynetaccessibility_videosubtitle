from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="SkynetVideoSubtitleRegistration",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("domain", models.CharField(db_index=True, max_length=255, unique=True)),
                ("adon_token", models.CharField(blank=True, default="", max_length=255)),
                ("adon_link", models.CharField(blank=True, default="", max_length=1024)),
                ("is_registered", models.BooleanField(default=False)),
                ("last_error", models.TextField(blank=True, default="")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Skynet Video Subtitle Registration",
                "verbose_name_plural": "Skynet Video Subtitle Registrations",
            },
        ),
    ]
