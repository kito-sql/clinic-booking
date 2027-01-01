"""Monthly figures for the manager. Counts only: no patient names, phone numbers or service names."""

from __future__ import annotations

from datetime import date, datetime, time

from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.template.response import TemplateResponse
from django.utils import timezone
from django.utils.translation import gettext as _

from messaging.models import OutboundMessage
from scheduling.models import Appointment

S = Appointment.Status


def month_start(value: str) -> date:
    """First day of "YYYY-MM"; the current month if the value is missing or invalid."""
    try:
        return date.fromisoformat(f"{value}-01")
    except ValueError:
        return timezone.localdate().replace(day=1)


def shift_month(month: date, by: int) -> date | None:
    """None outside the years a date can hold."""
    index = month.year * 12 + month.month - 1 + by
    return date(index // 12, index % 12 + 1, 1) if 12 <= index < 9999 * 12 else None


def no_show_rate(no_show: int, seen: int) -> int | None:
    """Percentage of the visits with a known result that the patient missed."""
    return round(100 * no_show / (no_show + seen)) if no_show + seen else None


def by_choice(queryset, field: str, choices) -> list[dict]:
    counts = dict(queryset.values_list(field).annotate(n=Count("pk")).order_by())
    return [{"label": label, "n": counts[value]} for value, label in choices if counts.get(value)]


def monthly_report(month: date) -> dict:
    tz = timezone.get_current_timezone()
    start = datetime.combine(month, time.min, tzinfo=tz)
    following = shift_month(month, 1)
    end = datetime.combine(following, time.min, tzinfo=tz) if following else datetime.combine(date.max, time.max, tzinfo=tz)
    appointments = Appointment.objects.filter(start_at__gte=start, start_at__lt=end)
    figures = {
        "total": Count("pk"),
        "seen": Count("pk", filter=Q(status=S.COMPLETED)),
        "no_show": Count("pk", filter=Q(status=S.NO_SHOW)),
        "cancelled": Count("pk", filter=Q(status=S.CANCELLED)),
    }
    totals = appointments.aggregate(**figures)
    doctors = list(
        appointments.values("provider__display_name").annotate(**figures)
        .order_by("provider__display_order", "provider__display_name", "provider")
    )
    for row in [totals, *doctors]:
        row["no_show_rate"] = no_show_rate(row["no_show"], row["seen"])
    return {
        "totals": totals,
        "doctors": doctors,
        "reasons": by_choice(
            appointments.filter(status=S.CANCELLED), "cancellation_reason", Appointment.CancellationReason.choices
        ),
        "messages_by_status": by_choice(
            OutboundMessage.objects.filter(scheduled_for__gte=start, scheduled_for__lt=end),
            "status", OutboundMessage.Status.choices,
        ),
    }


def report_view(model_admin, request):
    if not request.user.has_perm("scheduling.report_appointment"):
        raise PermissionDenied
    month = month_start(request.GET.get("month", ""))
    return TemplateResponse(request, "admin/scheduling/report.html", {
        **model_admin.admin_site.each_context(request),
        "opts": model_admin.model._meta,
        "title": _("Reports"),
        "month": month,
        "previous": shift_month(month, -1),
        "next": shift_month(month, 1),
        **monthly_report(month),
    })
