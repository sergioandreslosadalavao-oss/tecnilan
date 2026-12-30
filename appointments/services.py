from datetime import timedelta

from django.utils import timezone

from .models import AgendaConfig, Appointment, OpeningHours

DEFAULT_DURATION_MINUTES = 60


def get_agenda_config():
    config, _ = AgendaConfig.objects.get_or_create(pk=1)
    return config


def is_within_opening_hours(moment):
    """Return True if moment falls inside a configured opening block (Colombia time)."""
    local = timezone.localtime(moment)
    return OpeningHours.objects.filter(
        weekday=local.weekday(),
        opens_at__lte=local.time(),
        closes_at__gt=local.time(),
    ).exists()


def fits_opening_hours(moment, duration_minutes=None):
    """Return True if the whole interval [moment, moment + duration] fits one block."""
    if duration_minutes is None:
        duration_minutes = get_agenda_config().default_duration_minutes
    local = timezone.localtime(moment)
    end_local = local + timedelta(minutes=duration_minutes)
    if end_local.date() != local.date():
        return False
    return OpeningHours.objects.filter(
        weekday=local.weekday(),
        opens_at__lte=local.time(),
        closes_at__gte=end_local.time(),
    ).exists()


def _occupied_end(appointment, buffer_minutes):
    duration = appointment.estimated_duration_minutes
    if duration is None:
        duration = get_agenda_config().default_duration_minutes
    return appointment.scheduled_start + timedelta(
        minutes=duration + buffer_minutes
    )


def has_schedule_conflict(technician, start, duration_minutes=None, exclude_pk=None):
    if technician is None:
        return False
    config = get_agenda_config()
    if duration_minutes is None:
        duration_minutes = config.default_duration_minutes
    buffer = config.buffer_minutes
    occupied_end = start + timedelta(minutes=duration_minutes + buffer)
    candidates = Appointment.objects.filter(
        technician=technician,
        scheduled_start__lt=occupied_end,
    ).exclude(status=Appointment.Status.CANCELLED)
    if exclude_pk is not None:
        candidates = candidates.exclude(pk=exclude_pk)
    return any(
        candidate.scheduled_start < occupied_end
        and _occupied_end(candidate, buffer) > start
        for candidate in candidates
    )
