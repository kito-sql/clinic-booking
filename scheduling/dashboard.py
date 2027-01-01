"""Data for the staff home page ("Today") and the waiting-room chip in the top bar."""

from __future__ import annotations

from django.db.models import Count, Q
from django.utils import timezone

from scheduling.models import Appointment, Provider

S = Appointment.Status
EXPECTED = (S.BOOKED, S.CONFIRMED)


def can_see(request) -> bool:
    return request.user.is_active and request.user.has_perm("scheduling.view_appointment")


def waiting_count() -> int:
    return Appointment.objects.filter(status=S.ARRIVED, start_at__date=timezone.localdate()).count()


def today_overview(request) -> dict:
    """Next patients, the waiting room and per-doctor counts for today. Empty without permission."""
    if not can_see(request):
        return {}
    now = timezone.now()
    today = Appointment.objects.filter(start_at__date=timezone.localdate()).exclude(status=S.CANCELLED)
    by_status = dict(today.values_list("status").annotate(n=Count("id")).order_by())
    related = ("patient", "provider", "service")
    doctors = (
        Provider.objects.filter(is_active=True)
        .annotate(
            n=Count("appointments", filter=Q(appointments__in=today)),
            waiting=Count("appointments", filter=Q(appointments__in=today.filter(status=S.ARRIVED))),
            seen=Count("appointments", filter=Q(appointments__in=today.filter(status=S.COMPLETED))),
        )
        .order_by("display_order", "display_name")
    )
    return {"ov": {
        "total": sum(by_status.values()),
        "expected": sum(by_status.get(s, 0) for s in EXPECTED),
        "waiting": by_status.get(S.ARRIVED, 0),
        "seen": by_status.get(S.COMPLETED, 0),
        "next": list(today.filter(status__in=EXPECTED, end_at__gt=now).select_related(*related).order_by("start_at")[:8]),
        "waiting_list": list(today.filter(status=S.ARRIVED).select_related(*related).order_by("queue_number", "start_at")),
        "doctors": list(doctors),
    }}
