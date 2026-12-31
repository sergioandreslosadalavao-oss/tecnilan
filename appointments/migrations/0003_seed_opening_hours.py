from datetime import time

from django.db import migrations

# Tecnilan business hours (America/Bogota):
# Monday to Friday 07:00-12:00 and 14:00-18:00; Saturday 08:00-13:00.
DEFAULT_BLOCKS = (
    [(weekday, time(7, 0), time(12, 0)) for weekday in range(0, 5)]
    + [(weekday, time(14, 0), time(18, 0)) for weekday in range(0, 5)]
    + [(5, time(8, 0), time(13, 0))]
)


def seed_opening_hours(apps, schema_editor):
    OpeningHours = apps.get_model("appointments", "OpeningHours")
    for weekday, opens_at, closes_at in DEFAULT_BLOCKS:
        OpeningHours.objects.get_or_create(
            weekday=weekday, opens_at=opens_at, closes_at=closes_at
        )


def remove_default_opening_hours(apps, schema_editor):
    OpeningHours = apps.get_model("appointments", "OpeningHours")
    for weekday, opens_at, closes_at in DEFAULT_BLOCKS:
        OpeningHours.objects.filter(
            weekday=weekday, opens_at=opens_at, closes_at=closes_at
        ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("appointments", "0002_openinghours"),
    ]

    operations = [
        migrations.RunPython(seed_opening_hours, remove_default_opening_hours),
    ]
