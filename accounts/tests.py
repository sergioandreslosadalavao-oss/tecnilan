from django.test import TestCase
from django.urls import reverse

from .models import User


class UserModelTests(TestCase):
    def test_superuser_gets_admin_role_by_default(self):
        user = User.objects.create_superuser("root", "root@example.com", "secret")
        self.assertEqual(user.role, User.Role.ADMIN)

    def test_role_determines_agenda_permission(self):
        tech = User.objects.create_user("tech", password="pass12345")
        admin = User.objects.create_user("admin", password="pass12345", role=User.Role.ADMIN)
        self.assertTrue(admin.can_manage_agenda())
        self.assertFalse(tech.can_manage_agenda())


class AuthFlowTests(TestCase):
    def test_home_requires_login(self):
        response = self.client.get(reverse("home"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('home')}")

    def test_staff_can_login_and_see_home(self):
        User.objects.create_user("admin", password="pass12345", role=User.Role.ADMIN)
        response = self.client.post(
            reverse("login"), {"username": "admin", "password": "pass12345"}
        )
        self.assertRedirects(response, reverse("home"))
        home = self.client.get(reverse("home"))
        self.assertContains(home, "Panel")

    def test_invalid_credentials_do_not_login(self):
        User.objects.create_user("tech", password="pass12345")
        response = self.client.post(
            reverse("login"), {"username": "tech", "password": "wrong"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)


class BackupCommandTests(TestCase):
    def test_backup_command_exports_json_to_requested_path(self):
        import json
        import tempfile
        from pathlib import Path
        from django.core.management import call_command

        User.objects.create_user("tech", password="pass12345")
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "backup.json"
            call_command("backup_data", output=str(output))
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertIsInstance(data, list)
            self.assertTrue(any(item["model"] == "accounts.user" for item in data))


class RoleLoginTests(TestCase):
    def setUp(self):
        User.objects.create_user(
            "admin", password="pass12345", role=User.Role.ADMIN
        )
        User.objects.create_user("tech", password="pass12345")

    def test_admin_logs_in_through_admin_entry(self):
        response = self.client.post(
            reverse("login"), {"username": "admin", "password": "pass12345"}
        )
        self.assertRedirects(response, reverse("home"))

    def test_technician_is_rejected_from_admin_entry(self):
        response = self.client.post(
            reverse("login"), {"username": "tech", "password": "pass12345"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "solo para administradores")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_technician_logs_in_through_technician_entry(self):
        response = self.client.post(
            reverse("technician_login"), {"username": "tech", "password": "pass12345"}
        )
        self.assertRedirects(response, reverse("appointments:list"))

    def test_admin_is_rejected_from_technician_entry(self):
        response = self.client.post(
            reverse("technician_login"), {"username": "admin", "password": "pass12345"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "solo para técnicos")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_each_entry_links_to_the_other(self):
        admin_page = self.client.get(reverse("login"))
        self.assertContains(admin_page, reverse("technician_login"))
        tech_page = self.client.get(reverse("technician_login"))
        self.assertContains(tech_page, reverse("login"))


class TestEmailCommandTests(TestCase):
    def test_command_sends_test_email(self):
        from django.core import mail
        from django.core.management import call_command

        with self.settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            call_command("send_test_email", "destino@example.com")
            self.assertEqual(len(mail.outbox), 1)
            self.assertEqual(mail.outbox[0].to, ["destino@example.com"])
            self.assertIn("Prueba de correo", mail.outbox[0].subject)
