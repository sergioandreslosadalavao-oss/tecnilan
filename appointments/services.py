from datetime import timedelta

from django.utils import timezone

from .models import Appointment, OpeningHours

DEFAULT_DURATION_MINUTES = 60


def is_within_opening_hours(moment):
    """Return True if moment falls inside a configured opening block (Colombia time)."""
    local = timezone.localtime(moment)
    return OpeningHours.objects.filter(
        weekday=local.weekday(),
        opens_at__lte=local.time(),
        closes_at__gt=local.time(),
    ).exists()


def fits_opening_hours(moment, duration_minutes=DEFAULT_DURATION_MINUTES):
    """Return True if the whole interval [moment, moment + duration] fits one block."""
    local = timezone.localtime(moment)
    end_local = local + timedelta(minutes=duration_minutes)
    if end_local.date() != local.date():
        return False
    return OpeningHours.objects.filter(
        weekday=local.weekday(),
        opens_at__lte=local.time(),
        closes_at__gte=end_local.time(),
    ).exists()


def _appointment_end(appointment):
    duration = appointment.estimated_duration_minutes or DEFAULT_DURATION_MINUTES
    return appointment.scheduled_start + timedelta(minutes=duration)


def has_schedule_conflict(technician, start, duration_minutes, exclude_pk=None):
    if technician is None:
        return False
    end = start + timedelta(minutes=duration_minutes or DEFAULT_DURATION_MINUTES)
    candidates = Appointment.objects.filter(
        technician=technician,
        scheduled_start__lt=end,
    ).exclude(status=Appointment.Status.CANCELLED)
    if exclude_pk is not None:
        candidates = candidates.exclude(pk=exclude_pk)
    return any(candidate.scheduled_start < end and candidate_end > start
               for candidate in candidates
               for candidate_end in [_appointment_end(candidate)])
