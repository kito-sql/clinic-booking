"""Manager's monthly report: figures, month limits, permissions and no patient data."""

from datetime import date, timedelta

from django.test import TestCase, override_settings
from django.urls import reverse

from core.roles import MANAGER, RECEPTION
from core.testing import local_dt, make_appointment, make_patient, make_provider, make_service, make_staff
from messaging.models import OutboundMessage
from scheduling.reports import month_start, monthly_report, shift_month

URL = reverse("admin:scheduling_appointment_report")


@override_settings(SECURE_SSL_REDIRECT=False)
class ReportTests(TestCase):
    def setUp(self):
        self.service = make_service(30, name_fr="Service confidentiel")
        self.doctor = make_provider(self.service, display_name="Dr. Alpha")
        statuses = ["completed"] * 3 + ["no_show", "booked", "cancelled"]
        for i, status in enumerate(statuses):
            extra = {"cancellation_reason": "doctor_absent"} if status == "cancelled" else {}
            appt = make_appointment(self.doctor, self.service, local_dt(2026, 3, 10, 9 + i), status=status, **extra)
            OutboundMessage.objects.create(
                idempotency_key=f"k{i}", appointment=appt, appointment_version=1, kind="reminder", language="fr",
                scheduled_for=local_dt(2026, 3, 9, 9), status="failed" if i == 0 else "delivered",
            )

    def test_figures(self):
        report = monthly_report(date(2026, 3, 1))
        expected = {"total": 6, "seen": 3, "no_show": 1, "cancelled": 1, "no_show_rate": 25}
        self.assertEqual(report["totals"], expected)
        self.assertEqual(report["doctors"], [{"provider__display_name": "Dr. Alpha", **expected}])
        self.assertEqual([r["n"] for r in report["reasons"]], [1])
        self.assertEqual([m["n"] for m in report["messages_by_status"]], [5, 1])

    def test_month_limits_use_clinic_time(self):
        other = make_provider(self.service)
        make_appointment(other, self.service, local_dt(2026, 4, 1, 0))
        make_appointment(other, self.service, local_dt(2026, 4, 30, 23, 30))
        make_appointment(other, self.service, local_dt(2026, 4, 1, 0) - timedelta(minutes=30))
        make_appointment(other, self.service, local_dt(2026, 5, 1, 0))
        self.assertEqual(monthly_report(date(2026, 4, 1))["totals"]["total"], 2)
        self.assertEqual(monthly_report(date(2026, 3, 1))["totals"]["total"], 7)

    def test_empty_month_has_no_rate(self):
        self.assertIsNone(monthly_report(date(2020, 1, 1))["totals"]["no_show_rate"])

    def test_month_navigation(self):
        self.assertEqual(month_start("2026-02"), date(2026, 2, 1))
        self.assertEqual(month_start("nonsense").day, 1)
        self.assertEqual(shift_month(date(2026, 12, 1), 1), date(2027, 1, 1))
        self.assertEqual(shift_month(date(2026, 1, 1), -1), date(2025, 12, 1))
        self.assertIsNone(shift_month(date(9999, 12, 1), 1))
        self.assertIsNone(shift_month(date(1, 1, 1), -1))

    def test_only_managers_and_admins(self):
        self.assertEqual(self.client.get(URL).status_code, 302)
        for name, group, status in [("rec", RECEPTION, 403), ("man", MANAGER, 200)]:
            self.client.force_login(make_staff(name, group))
            self.assertEqual(self.client.get(URL).status_code, status)
            home = self.client.get(reverse("admin:index"))
            (self.assertContains if status == 200 else self.assertNotContains)(home, URL)
        self.client.force_login(make_staff("boss", is_superuser=True))
        self.assertEqual(self.client.get(URL).status_code, 200)

    def test_page_shows_no_patient_or_service(self):
        make_appointment(make_provider(self.service), self.service, local_dt(2026, 3, 11, 9),
                         patient=make_patient(full_name="Nom Secret", phone_e164="+21620999888"))
        self.client.force_login(make_staff("man", MANAGER))
        r = self.client.get(URL, {"month": "2026-03"})
        self.assertContains(r, "Dr. Alpha")
        for secret in ("Nom Secret", "20999888", "Service confidentiel"):
            self.assertNotContains(r, secret)

    def test_extreme_months_open(self):
        self.client.force_login(make_staff("man", MANAGER))
        for month in ("0001-01", "9999-12", "x"):
            self.assertEqual(self.client.get(URL, {"month": month}).status_code, 200, month)
