from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from core.otp import OptionalOTPAdminAuthenticationForm, two_factor_required


class ClinicAdminSite(admin.AdminSite):
    site_title = _("Clinic dashboard")
    site_header = _("Clinic dashboard")
    index_title = _("Reception")
    login_form = OptionalOTPAdminAuthenticationForm
    login_template = "admin/login_otp.html"

    def has_permission(self, request):
        if not super().has_permission(request):
            return False
        if two_factor_required(request.user):
            return request.user.is_verified()
        return True

    def each_context(self, request):
        context = super().each_context(request)
        from core.models import ClinicSettings  # avoid import at app-loading time

        try:
            name = ClinicSettings.get_solo().clinic_name
        except Exception:  # database not migrated yet
            name = None
        if name:
            context["site_header"] = name
            context["site_title"] = name
        from scheduling import dashboard

        if dashboard.can_see(request):
            context["waiting_now"] = dashboard.waiting_count  # called by the template, only where shown
        return context

    def index(self, request, extra_context=None):
        from scheduling.dashboard import today_overview

        return super().index(request, {**today_overview(request), **(extra_context or {})})
