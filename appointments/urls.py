from django.urls import path

from . import views

app_name = "appointments"

urlpatterns = [
    path("agenda/", views.agenda, name="list"),
    path("agenda/nueva/", views.appointment_create, name="create"),
    path("agenda/<int:pk>/", views.appointment_detail, name="detail"),
    path("agenda/<int:pk>/editar/", views.appointment_edit, name="edit"),
    path("agenda/<int:pk>/cierre/", views.appointment_closure, name="closure"),
    path("agenda/<int:pk>/compras/", views.purchase_add, name="purchase_add"),
    path(
        "agenda/<int:pk>/compras/<int:item_pk>/eliminar/",
        views.purchase_delete,
        name="purchase_delete",
    ),
    path("agenda/<int:pk>/comentarios/", views.comment_add, name="comment_add"),
    path("agenda/<int:pk>/cancelar/", views.appointment_cancel, name="cancel"),
    path("agenda/<int:pk>/estado/", views.appointment_status, name="status"),
]
