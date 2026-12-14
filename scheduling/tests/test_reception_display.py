"""Reception display aids: waiting time, today's list tabs, calendar counts and "now" marker,
show/hide password on the sign-in page."""

from datetime import time, timedelta

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from core.models import ClinicSettings
from core.roles import RECEPTION
from core.testing import make_appointment, make_provider, make_service, make_staff
from scheduling.models import Appointment


@override_settings(SECURE_SSL_REDIRECT=False)
class ReceptionDisplayTests(TestCase):
    def setUp(self):
        ClinicSettings.objects.update_or_create(pk=1, defaults={"slot_step_minutes": 15})
        self.client.force_login(make_staff("rec", RECEPTION))
        self.service = make_service(15)
        self.doctor = make_provider(self.service, weekdays=range(7), hours=(time(0), time(23, 59)))
        today = timezone.localdate()
        self.slot = lambda hh, mm=0: timezone.make_aware(timezone.datetime.combine(today, time(0))) + timedelta(hours=hh, minutes=mm)
        # One appointment per status, all today, at distinct times.
        self.appts = {}
        for i, status in enumerate(["booked", "confirmed", "arrived", "completed", "cancelled"]):
            self.appts[status] = make_appointment(self.doctor, self.service, self.slot(1, i * 15), status=status)

    def mark_waiting(self, minutes):
        a = self.appts["arrived"]
        Appointment.objects.filter(pk=a.pk).update(arrived_at=timezone.now() - timedelta(minutes=minutes), queue_number=4)
        a.refresh_from_db()
        return a

    # --- waiting time ---

    def test_waiting_minutes_only_while_arrived_today(self):
        a = self.mark_waiting(12)
        self.assertEqual(a.waiting_minutes, 12)
        self.assertIsNone(self.appts["booked"].waiting_minutes)
        a.arrived_at = timezone.now() - timedelta(days=1)
        self.assertIsNone(a.waiting_minutes)  # left "arrived" yesterday: not a live wait

    def test_list_shows_queue_and_wait(self):
        self.mark_waiting(12)
        r = self.client.get(reverse("admin:scheduling_appointment_changelist"), {"day": "today"})
        self.assertContains(r, "#4 · ")
        self.assertContains(r, "attend depuis 12 min")  # French: the admin default language
        self.assertContains(r, 'data-tpl="attend depuis __M__ min"')

    # --- today's list tabs ---

    def tab_counts(self, response):
        return [t["count"] for t in response.context["today_tabs"]]

    def test_today_tabs_count_and_filter(self):
        url = reverse("admin:scheduling_appointment_changelist")
        r = self.client.get(url, {"day": "today"})
        self.assertEqual(self.tab_counts(r), [5, 2, 1, 1])  # all, expected, waiting, seen
        r = self.client.get(url, {"day": "today", "status__in": "booked,confirmed"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual({a.status for a in r.context["cl"].result_list}, {"booked", "confirmed"})
        self.assertTrue(r.context["today_tabs"][1]["active"])

    def test_tabs_only_on_todays_list(self):
        r = self.client.get(reverse("admin:scheduling_appointment_changelist"))
        self.assertNotIn("today_tabs", r.context)
        self.assertNotContains(r, 'class="seg-tabs"')

    def test_waiting_tab_is_in_queue_order(self):
        second = make_appointment(self.doctor, self.service, self.slot(0, 30), status="arrived")
        self.mark_waiting(5)  # queue 4, booked 01:30
        Appointment.objects.filter(pk=second.pk).update(queue_number=7, arrived_at=timezone.now())
        r = self.client.get(reverse("admin:scheduling_appointment_changelist"),
                            {"day": "today", "status__exact": "arrived"})
        self.assertEqual([a.queue_number for a in r.context["cl"].result_list], [4, 7])

    # --- calendar ---

    def test_calendar_counts_active_appointments_and_marks_now(self):
        r = self.client.get(reverse("admin:scheduling_appointment_calendar"))
        self.assertEqual(r.context["columns"][0].count, 4)  # the cancelled one is not counted
        self.assertContains(r, "4 rendez-vous")
        self.assertTrue(r.context["show_now"])
        self.assertContains(r, "data-now=")
        self.assertEqual(sum(1 for _, _, is_now in r.context["grid"] if is_now), 1)

    def test_no_now_marker_on_other_days(self):
        tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()
        r = self.client.get(reverse("admin:scheduling_appointment_calendar"), {"date": tomorrow})
        self.assertFalse(r.context["show_now"])
        self.assertNotContains(r, "data-now=")


@override_settings(SECURE_SSL_REDIRECT=False)
class LoginPageTests(TestCase):
    def test_password_toggle_is_hidden_until_script_runs(self):
        r = self.client.get(reverse("admin:login"))
        self.assertContains(r, 'class="pw-toggle" hidden')
        self.assertContains(r, "js/login.js")


@override_settings(SECURE_SSL_REDIRECT=False)
class StaffHomeTests(TestCase):
    def setUp(self):
        ClinicSettings.get_solo()
        self.service = make_service(15)
        self.doctor = make_provider(self.service, weekdays=range(7), hours=(time(0), time(23, 59)))
        midnight = timezone.make_aware(timezone.datetime.combine(timezone.localdate(), time(0)))
        later = max(timezone.now() + timedelta(minutes=30), midnight)
        self.next = make_appointment(self.doctor, self.service, later.replace(second=0, microsecond=0), status="booked")
        self.waiting = make_appointment(self.doctor, self.service, midnight + timedelta(minutes=5), status="arrived")
        Appointment.objects.filter(pk=self.waiting.pk).update(arrived_at=timezone.now(), queue_number=1)

    def test_home_shows_today_overview_for_reception(self):
        self.client.force_login(make_staff("rec", RECEPTION))
        r = self.client.get(reverse("admin:index"))
        ov = r.context["ov"]
        self.assertEqual((ov["total"], ov["waiting"]), (2, 1))
        if self.next.start_at.date() == timezone.localdate():  # not when the test runs just before midnight
            self.assertIn(self.next, ov["next"])
        self.assertEqual(ov["waiting_list"], [self.waiting])
        self.assertContains(r, 'class="waiting-chip has-waiting"')
        self.assertContains(r, 'id="nav-sidebar"')  # the sidebar is part of the home layout

    def test_home_without_appointment_access_keeps_app_list(self):
        user = make_staff("plain")
        user.is_superuser = False
        user.save()
        self.client.force_login(user)
        r = self.client.get(reverse("admin:index"))
        self.assertNotIn("ov", r.context)
        self.assertNotContains(r, "waiting-chip")

    def test_login_page_shows_staff_panel(self):
        r = self.client.get(reverse("admin:login"))
        self.assertContains(r, 'class="login-aside"')
        self.assertContains(r, 'class="login-art"')
        self.assertContains(r, "fonts/fonts.css")  # self-hosted fonts, no third party
        self.assertNotContains(r, "googleapis")
