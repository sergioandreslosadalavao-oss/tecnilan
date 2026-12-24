from django.test import TestCase

from clients.models import Client, Equipment
from .models import ServiceRequest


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
