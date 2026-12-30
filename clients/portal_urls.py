from django.urls import path

from . import portal_views

app_name = "portal"

urlpatterns = [
    path("mi-servicio/<str:token>/", portal_views.portal_home, name="home"),
    path(
        "mi-servicio/<str:token>/citas/<int:pk>/comentarios/",
        portal_views.portal_comment,
        name="comment",
    ),
]
