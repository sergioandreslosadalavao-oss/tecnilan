from django.urls import path

from . import views

app_name = "service_requests"

urlpatterns = [
    path("solicitud/", views.public_create, name="public_create"),
    path("solicitud/enviada/", views.public_sent, name="public_sent"),
    path("solicitudes/", views.request_list, name="list"),
    path("solicitudes/nueva/", views.request_create, name="create"),
    path("solicitudes/<int:pk>/descartar/", views.request_discard, name="discard"),
]
