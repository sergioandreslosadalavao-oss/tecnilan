from datetime import timedelta

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from clients.models import Client
from .models import Appointment, Comment, PurchaseItem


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
