from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render
from django.urls import reverse

from appointments.models import Appointment
from .models import User
from service_requests.models import ServiceRequest


@login_required
def home(request):
    if request.user.can_manage_agenda():
        pending_requests = ServiceRequest.objects.filter(
            status=ServiceRequest.Status.PENDING_REVIEW
        ).count()
        appointments = (
            Appointment.objects.exclude(status=Appointment.Status.CANCELLED)
            .select_related("client", "technician")
            .order_by("scheduled_start")[:10]
        )
    else:
        pending_requests = None
        appointments = (
            Appointment.objects.filter(technician=request.user)
            .exclude(status=Appointment.Status.CANCELLED)
            .select_related("client", "technician")
            .order_by("scheduled_start")[:10]
        )

    return render(
        request,
        "accounts/home.html",
        {"pending_requests": pending_requests, "appointments": appointments},
    )


def contact(request):
    return render(request, "accounts/contact.html")


class RoleLoginView(LoginView):
    template_name = "accounts/login.html"
    allowed_roles = ()
    role_label = ""
    error_message = ""
    success_url_name = "home"
    other_login_url_name = None
    other_role_label = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["role_label"] = self.role_label
        context["other_role_label"] = self.other_role_label
        context["other_login_url"] = (
            reverse(self.other_login_url_name) if self.other_login_url_name else None
        )
        return context

    def _role_allowed(self, user):
        if user.role in self.allowed_roles:
            return True
        return user.is_superuser and User.Role.ADMIN in self.allowed_roles

    def form_valid(self, form):
        if not self._role_allowed(form.get_user()):
            form.add_error(None, self.error_message)
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_success_url(self):
        return self.get_redirect_url() or reverse(self.success_url_name)


class AdminLoginView(RoleLoginView):
    allowed_roles = (User.Role.ADMIN,)
    role_label = "Administrador"
    error_message = "Esta entrada es solo para administradores."
    success_url_name = "home"
    other_login_url_name = "technician_login"
    other_role_label = "Técnico"


class TechnicianLoginView(RoleLoginView):
    allowed_roles = (User.Role.TECHNICIAN,)
    role_label = "Técnico"
    error_message = "Esta entrada es solo para técnicos."
    success_url_name = "appointments:list"
    other_login_url_name = "login"
    other_role_label = "Administrador"


def privacy_policy(request):
    return render(request, "accounts/privacy_policy.html")


def terms(request):
    return render(request, "accounts/terms.html")
