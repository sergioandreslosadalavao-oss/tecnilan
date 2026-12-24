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
        User.objects.create_user("tech", password="pass12345")
        response = self.client.post(
            reverse("login"), {"username": "tech", "password": "pass12345"}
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
