from django.urls import path

from . import views

app_name = "clients"

urlpatterns = [
    path("", views.client_list, name="list"),
    path("nuevo/", views.client_create, name="create"),
    path("<int:pk>/", views.client_detail, name="detail"),
    path("<int:pk>/editar/", views.client_edit, name="edit"),
    path("<int:pk>/desactivar/", views.client_deactivate, name="deactivate"),
    path(
        "<int:pk>/regenerar-token/",
        views.client_regenerate_token,
        name="regenerate_token",
    ),
    path("<int:client_pk>/equipos/nuevo/", views.equipment_create, name="equipment_create"),
    path(
        "<int:client_pk>/equipos/<int:equipment_pk>/editar/",
        views.equipment_edit,
        name="equipment_edit",
    ),
]
