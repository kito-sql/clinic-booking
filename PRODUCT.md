# Product

Appointment booking and SMS reminders for one private clinic in Tunisia. Companion software, not a
medical record. See README.md for scope and architecture; this file is the brief for design work.

- **Patients** (French, Arabic RTL, English) book, move or cancel an appointment on their phone in under a
  minute, without an account. Success: they finish without help and trust the page is the clinic's.
- **Reception** runs the day from the staff dashboard: calendar, walk-ins and phone bookings, arrivals
  and queue numbers, printed day list. Success: the next action is always one click from the home page.
- **Manager** reads, and follows the month on the Reports page: appointments, no-shows, cancellations, SMS.

Constraints that bind every design: no third-party fonts, scripts, CDNs or analytics on patient pages
(data stays in Tunisia); pages work without JavaScript; staff pages stay standard Django admin controls;
no medical information anywhere in the interface or in SMS; every string translatable (FR, AR, EN).

Brand: none yet beyond the clinic's name ([CLINIC NAME] placeholder). The monogram mark uses its first
letter until the clinic supplies a logo. Visual system: DESIGN.md.
