from datetime import datetime, time, timedelta, timezone as dt_timezone
from zoneinfo import ZoneInfo

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from clients.models import Client
from service_requests.models import ServiceRequest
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


class AgendaServiceTests(TestCase):
    def setUp(self):
        self.client_obj = Client.objects.create(name="Ana", phone="+573001112233")

    def test_conflict_detects_overlapping_appointment_for_same_technician(self):
        from accounts.models import User
        from .services import has_schedule_conflict

        tech = User.objects.create_user("tech", password="pass12345")
        start = datetime(2026, 12, 28, 8, 0, tzinfo=BOGOTA)
        Appointment.objects.create(
            client=self.client_obj,
            technician=tech,
            scheduled_start=start,
            estimated_duration_minutes=60,
        )
        self.assertTrue(has_schedule_conflict(tech, start + timedelta(minutes=30), 60))
        self.assertFalse(has_schedule_conflict(tech, start + timedelta(minutes=60), 60))

    def test_cancelled_appointment_does_not_block_the_slot(self):
        from accounts.models import User
        from .services import has_schedule_conflict

        tech = User.objects.create_user("tech", password="password")
        start = datetime(2026, 12, 28, 8, 0, tzinfo=BOGOTA)
        Appointment.objects.create(
            client=self.client_obj,
            technician=tech,
            scheduled_start=start,
            estimated_duration_minutes=60,
            status=Appointment.Status.CANCELLED,
        )
        self.assertFalse(has_schedule_conflict(tech, start, 60))

    def test_duration_must_fit_inside_the_opening_block(self):
        from .services import fits_opening_hours

        self.assertTrue(
            fits_opening_hours(datetime(2026, 12, 28, 11, 30, tzinfo=BOGOTA), 30)
        )
        self.assertFalse(
            fits_opening_hours(datetime(2026, 12, 28, 11, 30, tzinfo=BOGOTA), 60)
        )


class AgendaPermissionTests(TestCase):
    def setUp(self):
        from accounts.models import User

        self.admin = User.objects.create_user(
            "admin", password="pass12345", role=User.Role.ADMIN
        )
        self.tech = User.objects.create_user("tech", password="pass12345")
        self.other_tech = User.objects.create_user("tech2", password="pass12345")
        self.client_obj = Client.objects.create(name="Ana", phone="+573001112233")
        self.start = timezone.now() + timedelta(days=1)
        self.appointment = Appointment.objects.create(
            client=self.client_obj,
            technician=self.tech,
            scheduled_start=self.start,
            estimated_duration_minutes=60,
        )

    def test_admin_only_agenda_actions_reject_technician(self):
        self.client.force_login(self.tech)
        self.assertEqual(self.client.get("/agenda/nueva/").status_code, 403)
        self.assertEqual(
            self.client.get(f"/agenda/{self.appointment.pk}/editar/").status_code, 403
        )
        self.assertEqual(
            self.client.post(f"/agenda/{self.appointment.pk}/cancelar/").status_code, 403
        )

    def test_technician_sees_only_own_appointments(self):
        other = Appointment.objects.create(
            client=self.client_obj,
            technician=self.other_tech,
            scheduled_start=self.start + timedelta(hours=2),
        )
        self.client.force_login(self.tech)
        response = self.client.get("/agenda/")
        self.assertContains(response, f"/agenda/{self.appointment.pk}/estado/")
        self.assertNotContains(response, f"/agenda/{other.pk}/estado/")

    def test_technician_can_change_status_of_own_appointment(self):
        self.client.force_login(self.tech)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/estado/",
            {"status": Appointment.Status.IN_PROGRESS},
        )
        self.assertEqual(response.status_code, 302)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, Appointment.Status.IN_PROGRESS)

    def test_technician_cannot_change_status_of_someone_elses_appointment(self):
        self.client.force_login(self.other_tech)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/estado/",
            {"status": Appointment.Status.DONE},
        )
        self.assertEqual(response.status_code, 403)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, Appointment.Status.WAITING)

    def test_technician_cannot_cancel_or_reschedule(self):
        self.client.force_login(self.tech)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/estado/",
            {"status": Appointment.Status.CANCELLED},
        )
        self.assertEqual(response.status_code, 403)


class AgendaSchedulingTests(TestCase):
    def setUp(self):
        from accounts.models import User
        from service_requests.models import ServiceRequest

        self.admin = User.objects.create_user(
            "admin", password="pass12345", role=User.Role.ADMIN
        )
        self.tech = User.objects.create_user("tech", password="pass12345")
        self.client_obj = Client.objects.create(name="Ana", phone="+573001112233")
        self.request = ServiceRequest.objects.create(
            client=self.client_obj,
            channel=ServiceRequest.Channel.CALL,
            problem_description="No enfría",
        )
        self.client.force_login(self.admin)

    def _payload(self, **overrides):
        data = {
            "client": self.client_obj.pk,
            "technician": self.tech.pk,
            "scheduled_date": "2026-12-28",
            "scheduled_time": "08:00",
            "estimated_duration_minutes": 60,
            "service_address": "Calle 1",
        }
        data.update(overrides)
        return data

    def test_admin_confirms_request_into_appointment(self):
        response = self.client.post(
            f"/agenda/nueva/?solicitud={self.request.pk}", self._payload()
        )
        self.assertEqual(response.status_code, 302)
        self.request.refresh_from_db()
        self.assertEqual(self.request.status, ServiceRequest.Status.CONFIRMED)
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.service_request, self.request)
        self.assertEqual(appointment.technician, self.tech)

    def test_closed_hours_are_rejected(self):
        response = self.client.post(
            "/agenda/nueva/",
            self._payload(scheduled_date="2026-12-27", scheduled_time="09:00"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 0)

    def test_conflicting_technician_slot_is_rejected(self):
        self.client.post("/agenda/nueva/", self._payload())
        response = self.client.post(
            "/agenda/nueva/", self._payload(scheduled_time="08:30")
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_admin_can_cancel_appointment(self):
        self.client.post("/agenda/nueva/", self._payload())
        appointment = Appointment.objects.get()
        response = self.client.post(f"/agenda/{appointment.pk}/cancelar/")
        self.assertEqual(response.status_code, 302)
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.Status.CANCELLED)

    def test_admin_can_discard_request(self):
        response = self.client.post(f"/solicitudes/{self.request.pk}/descartar/")
        self.assertEqual(response.status_code, 302)
        self.request.refresh_from_db()
        self.assertEqual(self.request.status, ServiceRequest.Status.DISCARDED)
        self.assertEqual(Appointment.objects.count(), 0)


class ServiceClosureTests(TestCase):
    def setUp(self):
        from accounts.models import User

        self.admin = User.objects.create_user(
            "admin", password="pass12345", role=User.Role.ADMIN
        )
        self.tech = User.objects.create_user("tech", password="pass12345")
        self.other_tech = User.objects.create_user("tech2", password="pass12345")
        self.client_obj = Client.objects.create(name="Ana", phone="+573001112233")
        self.appointment = Appointment.objects.create(
            client=self.client_obj,
            technician=self.tech,
            scheduled_start=timezone.now() + timedelta(days=1),
            estimated_duration_minutes=60,
        )

    def test_technician_sees_only_own_appointment_detail(self):
        self.client.force_login(self.tech)
        self.assertEqual(
            self.client.get(f"/agenda/{self.appointment.pk}/").status_code, 200
        )
        self.client.force_login(self.other_tech)
        self.assertEqual(
            self.client.get(f"/agenda/{self.appointment.pk}/").status_code, 403
        )

    def test_admin_sees_any_appointment_detail(self):
        self.client.force_login(self.admin)
        response = self.client.get(f"/agenda/{self.appointment.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.client_obj.name)

    def test_technician_records_service_closure_on_own_appointment(self):
        self.client.force_login(self.tech)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/cierre/",
            {
                "diagnosis": "Motor dañado",
                "work_performed": "Cambio de motor",
                "recommendations": "No sobrecargar",
                "actual_duration_minutes": 90,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.diagnosis, "Motor dañado")
        self.assertEqual(self.appointment.work_performed, "Cambio de motor")
        self.assertEqual(self.appointment.recommendations, "No sobrecargar")
        self.assertEqual(self.appointment.actual_duration_minutes, 90)

    def test_technician_cannot_record_closure_on_someone_elses_appointment(self):
        self.client.force_login(self.other_tech)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/cierre/", {"diagnosis": "X"}
        )
        self.assertEqual(response.status_code, 403)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.diagnosis, "")

    def test_admin_can_record_closure(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/cierre/",
            {"diagnosis": "Compresor", "actual_duration_minutes": 45},
        )
        self.assertEqual(response.status_code, 302)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.diagnosis, "Compresor")
        self.assertEqual(self.appointment.actual_duration_minutes, 45)

    def test_technician_adds_and_removes_purchase_items(self):
        self.client.force_login(self.tech)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/compras/",
            {"description": "Correa", "quantity": 2},
        )
        self.assertEqual(response.status_code, 302)
        item = self.appointment.purchase_items.get()
        self.assertEqual(item.description, "Correa")
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.created_by, self.tech)

        response = self.client.post(
            f"/agenda/{self.appointment.pk}/compras/{item.pk}/eliminar/"
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(self.appointment.purchase_items.exists())

    def test_purchase_items_require_visible_appointment(self):
        self.client.force_login(self.other_tech)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/compras/",
            {"description": "Correa", "quantity": 1},
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(self.appointment.purchase_items.exists())

    def test_staff_comments_are_shown_with_author(self):
        self.client.force_login(self.tech)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/comentarios/",
            {"body": "Se revisó el equipo"},
        )
        self.assertEqual(response.status_code, 302)
        comment = self.appointment.comments.get()
        self.assertEqual(comment.author_user, self.tech)
        self.assertEqual(comment.body, "Se revisó el equipo")
        response = self.client.get(f"/agenda/{self.appointment.pk}/")
        self.assertContains(response, "Se revisó el equipo")

    def test_technician_cannot_comment_on_someone_elses_appointment(self):
        self.client.force_login(self.other_tech)
        response = self.client.post(
            f"/agenda/{self.appointment.pk}/comentarios/", {"body": "Hola"}
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(self.appointment.comments.exists())

    def test_admin_can_comment(self):
        self.client.force_login(self.admin)
        self.client.post(
            f"/agenda/{self.appointment.pk}/comentarios/", {"body": "Confirmado"}
        )
        self.assertEqual(self.appointment.comments.get().author_user, self.admin)


class ClientPortalTests(TestCase):
    def setUp(self):
        self.client_obj = Client.objects.create(name="Ana", phone="+573001112233")
        self.other_client = Client.objects.create(name="Luis", phone="+573009998877")
        self.appointment = Appointment.objects.create(
            client=self.client_obj,
            scheduled_start=timezone.now() + timedelta(days=1),
            estimated_duration_minutes=60,
        )
        PurchaseItem.objects.create(
            appointment=self.appointment, description="Correa", quantity=2
        )
        self.other_appointment = Appointment.objects.create(
            client=self.other_client,
            scheduled_start=timezone.now() + timedelta(days=2),
        )

    def test_valid_token_shows_client_appointments_and_purchase_list(self):
        response = self.client.get(f"/mi-servicio/{self.client_obj.access_token}/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.client_obj.name)
        self.assertContains(response, "Correa")
        self.assertNotContains(response, self.other_client.name)

    def test_invalid_token_returns_404(self):
        response = self.client.get("/mi-servicio/token-invalido/")
        self.assertEqual(response.status_code, 404)

    def test_client_can_comment_on_own_appointment(self):
        response = self.client.post(
            f"/mi-servicio/{self.client_obj.access_token}/citas/{self.appointment.pk}/comentarios/",
            {"body": "¿A qué hora llegan?"},
        )
        self.assertEqual(response.status_code, 302)
        comment = self.appointment.comments.get()
        self.assertEqual(comment.author_client, self.client_obj)
        self.assertIsNone(comment.author_user)
        page = self.client.get(f"/mi-servicio/{self.client_obj.access_token}/")
        self.assertContains(page, "¿A qué hora llegan?")

    def test_client_cannot_comment_on_another_clients_appointment(self):
        response = self.client.post(
            f"/mi-servicio/{self.client_obj.access_token}/citas/{self.other_appointment.pk}/comentarios/",
            {"body": "Intruso"},
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(self.other_appointment.comments.exists())

    def test_empty_client_comment_is_rejected(self):
        self.client.post(
            f"/mi-servicio/{self.client_obj.access_token}/citas/{self.appointment.pk}/comentarios/",
            {"body": "   "},
        )
        self.assertFalse(self.appointment.comments.exists())

    def test_client_page_is_read_only_for_agenda(self):
        response = self.client.get(f"/mi-servicio/{self.client_obj.access_token}/")
        self.assertNotContains(response, "Cancelar cita")
        self.assertNotContains(response, "Editar")

    def test_admin_can_regenerate_token_and_old_link_stops_working(self):
        admin = User.objects.create_user(
            "admin", password="pass12345", role=User.Role.ADMIN
        )
        tech = User.objects.create_user("tech", password="pass12345")
        old_token = self.client_obj.access_token
        self.client.force_login(tech)
        self.assertEqual(
            self.client.post(f"/clientes/{self.client_obj.pk}/regenerar-token/").status_code,
            403,
        )
        self.client.force_login(admin)
        response = self.client.post(
            f"/clientes/{self.client_obj.pk}/regenerar-token/"
        )
        self.assertEqual(response.status_code, 302)
        self.client_obj.refresh_from_db()
        self.assertNotEqual(self.client_obj.access_token, old_token)
        self.assertEqual(self.client.get(f"/mi-servicio/{old_token}/").status_code, 404)
        self.assertEqual(
            self.client.get(f"/mi-servicio/{self.client_obj.access_token}/").status_code,
            200,
        )


class AgendaConfigTests(TestCase):
    def test_default_config_is_created_once(self):
        from .models import AgendaConfig
        from .services import get_agenda_config

        config = get_agenda_config()
        self.assertEqual(config.default_duration_minutes, 60)
        self.assertEqual(config.buffer_minutes, 0)
        get_agenda_config()
        self.assertEqual(AgendaConfig.objects.count(), 1)

    def test_buffer_blocks_the_margin_between_appointments(self):
        from accounts.models import User
        from .models import AgendaConfig
        from .services import has_schedule_conflict

        tech = User.objects.create_user("tech", password="pass12345")
        client_obj = Client.objects.create(name="Ana", phone="+573001112233")
        config = AgendaConfig.objects.create(pk=1, buffer_minutes=15)
        start = datetime(2026, 12, 28, 8, 0, tzinfo=BOGOTA)
        Appointment.objects.create(
            client=client_obj,
            technician=tech,
            scheduled_start=start,
            estimated_duration_minutes=60,
        )
        # 08:00-09:00 + 15 min buffer occupies until 09:15
        self.assertTrue(
            has_schedule_conflict(tech, start + timedelta(minutes=70), 60)
        )
        self.assertFalse(
            has_schedule_conflict(tech, start + timedelta(minutes=75), 60)
        )
        self.assertEqual(config.buffer_minutes, 15)

    def test_appointment_form_uses_configured_default_duration(self):
        from accounts.models import User
        from .forms import AppointmentForm
        from .models import AgendaConfig

        AgendaConfig.objects.create(pk=1, default_duration_minutes=90)
        form = AppointmentForm()
        self.assertEqual(form.fields["estimated_duration_minutes"].initial, 90)

    def test_configured_default_duration_is_used_when_missing(self):
        from accounts.models import User
        from .models import AgendaConfig
        from .services import has_schedule_conflict

        tech = User.objects.create_user("tech", password="pass12345")
        client_obj = Client.objects.create(name="Ana", phone="+573001112233")
        AgendaConfig.objects.create(pk=1, default_duration_minutes=120)
        start = datetime(2026, 12, 28, 8, 0, tzinfo=BOGOTA)
        Appointment.objects.create(
            client=client_obj,
            technician=tech,
            scheduled_start=start,
        )
        # Default 120 min blocks 08:00-10:00
        self.assertTrue(
            has_schedule_conflict(tech, start + timedelta(minutes=90))
        )
        self.assertFalse(
            has_schedule_conflict(tech, start + timedelta(minutes=120))
        )


class PortalSecurityTests(TestCase):
    def test_portal_response_is_not_cached(self):
        client_obj = Client.objects.create(name="Ana", phone="+573001112233")
        response = self.client.get(f"/mi-servicio/{client_obj.access_token}/")
        self.assertIn("no-store", response["Cache-Control"])

    def test_staff_pages_require_login(self):
        for url in ["/", "/clientes/", "/solicitudes/", "/agenda/"]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)


class AppointmentEmailTests(TestCase):
    def setUp(self):
        from django.core import mail
        from accounts.models import User
        from service_requests.models import ServiceRequest

        self.mail = mail
        self.admin = User.objects.create_user(
            "admin", password="pass12345", role=User.Role.ADMIN
        )
        self.tech = User.objects.create_user("tech", password="pass12345")
        self.client_obj = Client.objects.create(
            name="Ana", phone="+573001112233", email="ana@example.com"
        )
        self.request = ServiceRequest.objects.create(
            client=self.client_obj,
            channel=ServiceRequest.Channel.CALL,
            problem_description="No enfría",
        )
        self.client.force_login(self.admin)

    def _payload(self, **overrides):
        data = {
            "client": self.client_obj.pk,
            "technician": self.tech.pk,
            "scheduled_date": "2026-12-28",
            "scheduled_time": "08:00",
            "estimated_duration_minutes": 60,
            "service_address": "Calle 1",
        }
        data.update(overrides)
        return data

    def test_confirmation_email_is_sent_with_portal_link(self):
        from django.core import mail

        with self.settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            self.client.post(
                f"/agenda/nueva/?solicitud={self.request.pk}", self._payload()
            )
            self.assertEqual(len(mail.outbox), 1)
            email = mail.outbox[0]
            self.assertEqual(email.to, ["ana@example.com"])
            self.assertIn("Cita confirmada", email.subject)
            self.assertIn("28/12/2026", email.body)
            self.assertIn(
                f"/mi-servicio/{self.client_obj.access_token}/", email.body
            )

    def test_no_email_is_sent_without_client_email(self):
        from django.core import mail

        self.client_obj.email = ""
        self.client_obj.save()
        with self.settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            self.client.post("/agenda/nueva/", self._payload())
            self.assertEqual(len(mail.outbox), 0)

    def test_email_failure_does_not_block_scheduling(self):
        from unittest import mock

        with mock.patch(
            "appointments.notifications.send_mail", side_effect=RuntimeError("smtp caido")
        ):
            response = self.client.post("/agenda/nueva/", self._payload())
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Appointment.objects.count(), 1)


class LegalPagesTests(TestCase):
    def test_privacy_policy_page_has_required_sections(self):
        response = self.client.get("/politica-de-privacidad/")
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        for text in [
            "Ley 1581 de 2012",
            "3188106194",
            "jlosadaruiz@gmail.com",
            "Derechos",
            "seguridad",
            "vigencia",
        ]:
            self.assertIn(text, content)

    def test_terms_page_exists(self):
        response = self.client.get("/terminos/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Términos")

    def test_public_form_links_policy_and_terms(self):
        response = self.client.get("/solicitud/")
        self.assertContains(response, "/politica-de-privacidad/")
        self.assertContains(response, "/terminos/")
