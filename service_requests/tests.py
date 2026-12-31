from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from appointments.models import Appointment
from clients.models import Client, Equipment
from .models import ServiceRequest

PUBLIC_DATA = {
    "name": "Ana Pérez",
    "phone": "+57 300 111 2233",
    "email": "ana@example.com",
    "appliance_type": "Lavadora",
    "brand": "LG",
    "model": "WM",
    "serial_number": "SN-1",
    "problem_description": "No centrifuga",
    "service_address": "Calle 1 # 2-3",
    "preferred_date": "2026-12-30",
    "preferred_time_slot": "mañana",
    "data_consent": "on",
}


class ServiceRequestModelTests(TestCase):
    def test_new_request_defaults_to_pending_review(self):
        client = Client.objects.create(name="Ana", phone="+573001112233")
        equipment = Equipment.objects.create(client=client, appliance_type="Nevera")
        request = ServiceRequest.objects.create(
            client=client,
            equipment=equipment,
            channel=ServiceRequest.Channel.CALL,
            problem_description="No enfría",
        )
        self.assertEqual(request.status, ServiceRequest.Status.PENDING_REVIEW)
        self.assertEqual(str(request), f"Solicitud #{request.pk} - Ana")


class PublicRequestFormTests(TestCase):
    def test_public_form_is_open_without_login(self):
        response = self.client.get(reverse("service_requests:public_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Solicitud de servicio")

    def test_public_submission_creates_pending_request_and_no_appointment(self):
        response = self.client.post(
            reverse("service_requests:public_create"), PUBLIC_DATA
        )
        self.assertRedirects(response, reverse("service_requests:public_sent"))

        client = Client.objects.get(phone="+573001112233")
        self.assertEqual(client.name, "Ana Pérez")
        equipment = Equipment.objects.get(client=client)
        self.assertEqual(equipment.appliance_type, "Lavadora")

        request = ServiceRequest.objects.get()
        self.assertEqual(request.client, client)
        self.assertEqual(request.equipment, equipment)
        self.assertEqual(request.channel, ServiceRequest.Channel.WEB)
        self.assertEqual(request.status, ServiceRequest.Status.PENDING_REVIEW)
        self.assertIsNone(request.created_by)
        self.assertTrue(request.data_consent)
        self.assertIsNotNone(request.data_consent_at)
        self.assertEqual(Appointment.objects.count(), 0)

    def test_existing_phone_reuses_client(self):
        existing = Client.objects.create(name="Ana", phone="+573001112233")
        self.client.post(reverse("service_requests:public_create"), PUBLIC_DATA)
        self.assertEqual(Client.objects.count(), 1)
        self.assertEqual(ServiceRequest.objects.get().client, existing)

    def test_same_equipment_is_reused_for_same_client(self):
        existing = Client.objects.create(name="Ana", phone="+573001112233")
        Equipment.objects.create(
            client=existing,
            appliance_type="Lavadora",
            brand="LG",
            model="WM",
            serial_number="SN-1",
        )
        self.client.post(reverse("service_requests:public_create"), PUBLIC_DATA)
        self.assertEqual(Equipment.objects.count(), 1)
        self.assertEqual(ServiceRequest.objects.get().equipment.client, existing)

    def test_submission_requires_data_consent(self):
        data = dict(PUBLIC_DATA)
        data.pop("data_consent")
        response = self.client.post(reverse("service_requests:public_create"), data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ServiceRequest.objects.count(), 0)
        self.assertEqual(Client.objects.count(), 0)


class StaffRequestTests(TestCase):
    STAFF_DATA = {
        "name": "Luis",
        "phone": "300 999 8877",
        "channel": "call",
        "appliance_type": "Nevera",
        "problem_description": "No enfría",
        "preferred_time_slot": "tarde",
    }

    def setUp(self):
        self.admin = User.objects.create_user(
            "admin", password="pass12345", role=User.Role.ADMIN
        )
        self.technician = User.objects.create_user("tech", password="pass12345")

    def test_request_pages_require_admin(self):
        response = self.client.get(reverse("service_requests:create"))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('service_requests:create')}"
        )
        self.client.force_login(self.technician)
        self.assertEqual(
            self.client.get(reverse("service_requests:create")).status_code, 403
        )
        self.assertEqual(
            self.client.get(reverse("service_requests:list")).status_code, 403
        )

    def test_admin_registers_manual_request_from_a_call(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("service_requests:create"), self.STAFF_DATA)
        self.assertRedirects(response, reverse("service_requests:list"))

        client = Client.objects.get(phone="3009998877")
        self.assertEqual(client.name, "Luis")
        request = ServiceRequest.objects.get()
        self.assertEqual(request.channel, ServiceRequest.Channel.CALL)
        self.assertEqual(request.created_by, self.admin)
        self.assertEqual(request.status, ServiceRequest.Status.PENDING_REVIEW)
        self.assertFalse(request.data_consent)

    def test_admin_request_reuses_client_by_phone(self):
        existing = Client.objects.create(name="Luis", phone="3009998877")
        self.client.force_login(self.admin)
        self.client.post(reverse("service_requests:create"), self.STAFF_DATA)
        self.assertEqual(Client.objects.count(), 1)
        self.assertEqual(ServiceRequest.objects.get().client, existing)

    def test_admin_list_shows_requests(self):
        client_obj = Client.objects.create(name="Ana", phone="+573001112233")
        ServiceRequest.objects.create(
            client=client_obj,
            channel=ServiceRequest.Channel.CALL,
            problem_description="Fuga de agua",
        )
        self.client.force_login(self.admin)
        response = self.client.get(reverse("service_requests:list"))
        self.assertContains(response, "Ana")
        self.assertContains(response, "Fuga de agua")


class ContactPageTests(TestCase):
    def test_contact_page_shows_company_contacts(self):
        response = self.client.get("/contacto/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "3188106194")
        self.assertContains(response, "jlosadaruiz@gmail.com")
        self.assertContains(response, "jtavito14@hotmail.com")
        self.assertContains(response, "Tecnilan")

    def test_public_form_links_to_contact_and_lists_data_use_notice(self):
        response = self.client.get("/solicitud/")
        self.assertContains(response, "/contacto/")
        self.assertContains(response, "1581")


class EmailCaptureTests(TestCase):
    def test_public_form_fills_missing_client_email(self):
        client = Client.objects.create(name="Ana", phone="+573001112233")
        self.client.post(reverse("service_requests:public_create"), PUBLIC_DATA)
        client.refresh_from_db()
        self.assertEqual(client.email, "ana@example.com")
        self.assertEqual(Client.objects.count(), 1)
