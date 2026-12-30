from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("clientes/", include("clients.urls")),
    path("", include("clients.portal_urls")),
    path("", include("service_requests.urls")),
    path("", include("appointments.urls")),
    path("", include("accounts.urls")),
]
