from django.urls import path

from . import views

app_name = "appointments"

urlpatterns = [
    path("agenda/", views.agenda, name="list"),
    path("agenda/nueva/", views.appointment_create, name="create"),
    path("agenda/<int:pk>/editar/", views.appointment_edit, name="edit"),
    path("agenda/<int:pk>/cancelar/", views.appointment_cancel, name="cancel"),
    path("agenda/<int:pk>/estado/", views.appointment_status, name="status"),
]
