"""
Phase 2: registration moved entirely client-side (see api.js's getStart()
and views.py), so the server-side registration record - and the launcher
proxy that sat on top of it - are no longer needed.

This migration:
  1. Deletes the old `VideoSubtitleLauncher` proxy model.
  2. Drops the `SkynetVideoSubtitleRegistration` table it was a proxy of.
  3. Re-creates `VideoSubtitleLauncher` as its own unmanaged
     (`managed = False`) model with no real fields, matching models.py -
     Django needs a model in migration state to register with the admin
     site, but since it is unmanaged this creates no database table.
"""
"""
Phase 2: registration moved entirely client-side (see api.js's getStart()
and views.py), so the server-side registration record - and the launcher
proxy that sat on top of it - are no longer needed.

This migration:
  1. Removes `VideoSubtitleLauncher` (the old proxy model) and
     `SkynetVideoSubtitleRegistration` from migration STATE only.
  2. Re-creates `VideoSubtitleLauncher` as its own unmanaged
     (`managed = False`) model with no real fields, matching models.py -
     Django needs a model in migration state to register with the admin
     site, but since it is unmanaged this creates no database table.
  3. Drops the `SkynetVideoSubtitleRegistration` table with
     `DROP TABLE IF EXISTS`, deliberately NOT via the default
     `DeleteModel` database operation.

Why #3 matters: Django's automatic `DeleteModel` issues a plain
`DROP TABLE` and errors out (`OperationalError: no such table: ...`) if
that table isn't actually present in the database - which happens for any
install where 0001/0002 were already recorded as applied (e.g. upgrading
an existing Phase 1 install where migration history predates this table
for some other reason, a database that was reset without its migration
history, etc.). Using `SeparateDatabaseAndState` with `RunSQL ... IF
EXISTS` makes this migration safe to apply whether or not the table was
ever actually created.
"""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("skynet_video_subtitle", "0002_videosubtitlelauncher"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.DeleteModel(
                    name="VideoSubtitleLauncher",
                ),
                migrations.DeleteModel(
                    name="SkynetVideoSubtitleRegistration",
                ),
                migrations.CreateModel(
                    name="VideoSubtitleLauncher",
                    fields=[
                        (
                            "id",
                            models.AutoField(
                                auto_created=True,
                                primary_key=True,
                                serialize=False,
                                verbose_name="ID",
                            ),
                        ),
                    ],
                    options={
                        "verbose_name": "SkynetAccessibility Video-Subtitle",
                        "verbose_name_plural": "SkynetAccessibility Video-Subtitle",
                        "managed": False,
                    },
                ),
            ],
            database_operations=[
                # VideoSubtitleLauncher was always a proxy (no table of its
                # own) and the new one is unmanaged, so there is nothing to
                # create or drop for it - only the registration table needs
                # a real DB operation, and it must tolerate not existing.
                migrations.RunSQL(
                    sql="DROP TABLE IF EXISTS skynet_video_subtitle_skynetvideosubtitleregistration;",
                    reverse_sql=migrations.RunSQL.noop,
                ),
            ],
        ),
    ]
