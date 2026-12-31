from datetime import datetime, time, timedelta, timezone as dt_timezone
from zoneinfo import ZoneInfo

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from clients.models import Client
from .models import Appointment, Comment, OpeningHours, PurchaseItem
from .services import is_within_opening_hours

BOGOTA = ZoneInfo("America/Bogota")


class AppointmentModelTests(TestCase):
    def setUp(self):
        self.client_obj = Client.objects.create(name="Ana", phone="+573001112233")

    def _create_appointment(self):
        return Appointment.objects.create(
            client=self.client_obj,
            scheduled_start=timezone.now() + timedelta(days=1),
        )

    def test_new_appointment_defaults_to_waiting(self):
        appointment = self._create_appointment()
        self.assertEqual(appointment.status, Appointment.Status.WAITING)

    def test_comment_requires_exactly_one_author(self):
        appointment = self._create_appointment()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Comment.objects.create(appointment=appointment, body="Sin autor")

    def test_client_can_comment_on_appointment(self):
        appointment = self._create_appointment()
        comment = Comment.objects.create(
            appointment=appointment, author_client=self.client_obj, body="Gracias"
        )
        self.assertEqual(list(appointment.comments.all()), [comment])

    def test_purchase_items_are_linked_to_appointment(self):
        appointment = self._create_appointment()
        item = PurchaseItem.objects.create(
            appointment=appointment, description="Correa nueva"
        )
        self.assertEqual(list(appointment.purchase_items.all()), [item])


class OpeningHoursTests(TestCase):
    def test_weekday_morning_is_open(self):
        moment = datetime(2026, 12, 28, 8, 0, tzinfo=BOGOTA)
        self.assertTrue(is_within_opening_hours(moment))

    def test_weekday_lunch_break_is_closed(self):
        moment = datetime(2026, 12, 28, 13, 0, tzinfo=BOGOTA)
        self.assertFalse(is_within_opening_hours(moment))

    def test_weekday_afternoon_is_open(self):
        moment = datetime(2026, 12, 28, 15, 0, tzinfo=BOGOTA)
        self.assertTrue(is_within_opening_hours(moment))

    def test_opening_boundary_is_included_and_closing_boundary_excluded(self):
        opens = datetime(2026, 12, 28, 7, 0, tzinfo=BOGOTA)
        closes_morning = datetime(2026, 12, 28, 12, 0, tzinfo=BOGOTA)
        closes_afternoon = datetime(2026, 12, 28, 18, 0, tzinfo=BOGOTA)
        self.assertTrue(is_within_opening_hours(opens))
        self.assertFalse(is_within_opening_hours(closes_morning))
        self.assertFalse(is_within_opening_hours(closes_afternoon))

    def test_saturday_hours(self):
        self.assertTrue(
            is_within_opening_hours(datetime(2026, 12, 26, 9, 0, tzinfo=BOGOTA))
        )
        self.assertFalse(
            is_within_opening_hours(datetime(2026, 12, 26, 14, 0, tzinfo=BOGOTA))
        )

    def test_sunday_is_closed(self):
        self.assertFalse(
            is_within_opening_hours(datetime(2026, 12, 27, 10, 0, tzinfo=BOGOTA))
        )

    def test_utc_datetime_is_converted_to_colombia_time(self):
        # 13:00 UTC is 08:00 in Bogota (UTC-5)
        moment = datetime(2026, 12, 28, 13, 0, tzinfo=dt_timezone.utc)
        self.assertTrue(is_within_opening_hours(moment))

    def test_admin_can_add_a_custom_block(self):
        OpeningHours.objects.create(
            weekday=OpeningHours.Weekday.SUNDAY,
            opens_at=time(9, 0),
            closes_at=time(11, 0),
        )
        self.assertTrue(
            is_within_opening_hours(datetime(2026, 12, 27, 10, 0, tzinfo=BOGOTA))
        )

    def test_block_must_close_after_it_opens(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                OpeningHours.objects.create(
                    weekday=OpeningHours.Weekday.MONDAY,
                    opens_at=time(12, 0),
                    closes_at=time(11, 0),
                )
