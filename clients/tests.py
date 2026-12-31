from django.db import IntegrityError
from django.test import TestCase

from .models import Client, Equipment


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
