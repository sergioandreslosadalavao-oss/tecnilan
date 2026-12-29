from django.utils import timezone

from .models import OpeningHours


def is_within_opening_hours(moment):
    """Return True if moment falls inside a configured opening block (Colombia time)."""
    local = timezone.localtime(moment)
    return OpeningHours.objects.filter(
        weekday=local.weekday(),
        opens_at__lte=local.time(),
        closes_at__gt=local.time(),
    ).exists()
