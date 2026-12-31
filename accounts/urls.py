from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.AdminLoginView.as_view(), name="login"),
    path(
        "login/tecnico/",
        views.TechnicianLoginView.as_view(),
        name="technician_login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("contacto/", views.contact, name="contact"),
    path(
        "politica-de-privacidad/", views.privacy_policy, name="privacy_policy"
    ),
    path("terminos/", views.terms, name="terms"),
    path("", views.home, name="home"),
]
