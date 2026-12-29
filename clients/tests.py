from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from accounts.models import User

from .models import Client, Equipment
from .services import normalize_phone


class PhoneNormalizationTests(TestCase):
    def test_removes_spaces_and_separators(self):
        self.assertEqual(normalize_phone("+57 300-111-2233"), "+573001112233")
        self.assertEqual(normalize_phone("(300) 111 2233"), "3001112233")

    def test_empty_input_returns_empty_string(self):
        self.assertEqual(normalize_phone("   "), "")


class ClientModelTests(TestCase):
    def test_client_gets_an_access_token(self):
        client = Client.objects.create(name="Ana", phone="+573001112233")
        self.assertGreaterEqual(len(client.access_token), 32)

    def test_phone_is_unique(self):
        Client.objects.create(name="Ana", phone="+573001112233")
        with self.assertRaises(IntegrityError):
            Client.objects.create(name="Luis", phone="+573001112233")

    def test_equipment_belongs_to_client(self):
        owner = Client.objects.create(name="Ana", phone="+573001112233")
        washer = Equipment.objects.create(client=owner, appliance_type="Lavadora", brand="LG")
        self.assertEqual(list(owner.equipment.all()), [washer])
        self.assertEqual(str(washer), "Lavadora LG")


class ClientPanelTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            "admin", password="pass12345", role=User.Role.ADMIN
        )
        self.technician = User.objects.create_user("tech", password="pass12345")
        self.client_record = Client.objects.create(name="Ana Pérez", phone="+573001112233")
        self.equipment = Equipment.objects.create(
            client=self.client_record, appliance_type="Nevera", brand="LG"
        )

    def test_client_pages_require_login(self):
        response = self.client.get(reverse("clients:list"))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('clients:list')}"
        )

    def test_technician_is_forbidden_from_client_pages(self):
        self.client.force_login(self.technician)
        response = self.client.get(reverse("clients:list"))
        self.assertEqual(response.status_code, 403)

    def test_admin_can_search_clients_by_name_or_phone(self):
        self.client.force_login(self.admin)
        response = self.client.get(reverse("clients:list"), {"q": "Ana"})
        self.assertContains(response, "Ana Pérez")
        self.assertNotContains(response, "No se encontraron clientes")

        response = self.client.get(reverse("clients:list"), {"q": "3001112233"})
        self.assertContains(response, "Ana Pérez")

    def test_admin_can_create_client_and_edit_client(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("clients:create"),
            {"name": "Luis", "phone": "+573009998877", "preferred_channel": "call"},
        )
        created = Client.objects.get(phone="+573009998877")
        self.assertRedirects(response, reverse("clients:detail", args=[created.pk]))

        response = self.client.post(
            reverse("clients:edit", args=[created.pk]),
            {"name": "Luis Gómez", "phone": "+573009998877", "preferred_channel": "call"},
        )
        created.refresh_from_db()
        self.assertRedirects(response, reverse("clients:detail", args=[created.pk]))
        self.assertEqual(created.name, "Luis Gómez")

    def test_duplicate_phone_is_shown_as_form_error(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("clients:create"),
            {"name": "Otra Ana", "phone": self.client_record.phone},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ya existe un cliente con este teléfono")

    def test_admin_can_add_and_edit_equipment_from_client_detail(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("clients:equipment_create", args=[self.client_record.pk]),
            {"appliance_type": "Lavadora", "brand": "Samsung", "model": "WW"},
        )
        self.assertRedirects(response, reverse("clients:detail", args=[self.client_record.pk]))
        equipment = Equipment.objects.get(client=self.client_record, appliance_type="Lavadora")

        response = self.client.post(
            reverse("clients:equipment_edit", args=[self.client_record.pk, equipment.pk]),
            {"appliance_type": "Lavadora", "brand": "Samsung", "model": "WW20"},
        )
        equipment.refresh_from_db()
        self.assertRedirects(response, reverse("clients:detail", args=[self.client_record.pk]))
        self.assertEqual(equipment.model, "WW20")

    def test_admin_can_deactivate_client_without_deleting_history(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("clients:deactivate", args=[self.client_record.pk]))
        self.client_record.refresh_from_db()
        self.assertRedirects(response, reverse("clients:list"))
        self.assertFalse(self.client_record.active)
        self.assertTrue(Equipment.objects.filter(pk=self.equipment.pk).exists())
