# Design system: "Olive grove and sea"

Calm, plain and professional. Every surface is a working screen (patients book, reception runs the day),
so the interface stays familiar: standard controls, one system font stack, no decoration that does not
carry meaning. The character comes from colour and one signature element, the appointment card.

Files: `static/css/booking.css` (patient pages), `static/css/admin_theme.css` (staff dashboard, Django
admin variables), `static/css/admin_calendar.css` (calendar, quick booking), `static/css/print.css`.

## Scene

- Patients: on a phone, often outdoors in daylight or at home in the evening, sometimes older or not
  used to forms. Light theme, large touch targets (≥ 44 px), one decision per screen.
- Reception: at a desk PC all day under office lighting. Light theme by default (low-glare tinted ground,
  never pure white), dark theme available through Django's toggle.

## Colour (light)

| Token | Hex | Use |
|---|---|---|
| ground | `#f1f3ee` | page background (limestone with a touch of olive) |
| surface | `#fcfcfa` | lists, cards, inputs |
| surface-2 | `#e8ece6` | secondary panels, breadcrumbs, `+216` prefix |
| line / line-strong | `#d5dbd3` / `#b9c2b7` | borders, time buttons |
| ink / ink-2 | `#1f2a24` / `#4e5b53` | text / secondary text (≥ 6:1 on surface) |
| shell | `#2e4038` | header bar, date tile (olive-slate) |
| sand | `#e9dfc3` | clinic mark, current language, date-tile labels |
| sea / sea-hover | `#2d5f7a` / `#244e65` | primary actions, selection, links (6.9:1 with white) |
| sea-soft | `#e3edf2` | hover and selected backgrounds |
| sage-ink / sage-soft | `#2f5e3d` / `#e5efe7` | success, completed progress steps, "first available" |
| clay / clay-soft | `#a33a2c` / `#f5e6e3` | errors, cancel (6.4:1 with white) |

Appointment status (calendar, legend): booked = sea tint, confirmed = sage, arrived = sand,
completed = stone, no-show = clay; each as `--st-<status>-bg / -line / -ink` in `admin_theme.css`
(light and dark values). Status is shown by a full border and tint, never by a bar down one side.

Strategy: restrained. Neutrals carry the page; sea is reserved for actions and the current selection;
the olive shell frames every screen (header bar, date tile).

## Type

One family: the platform's UI font (`system-ui`, Segoe UI, Roboto, Noto Sans, Noto Sans Arabic, Tahoma).
No web fonts: nothing is loaded from third parties, pages stay small. Arabic pages use 18 px body text,
French/English 17 px. Fixed rem scale: h1 1.45 rem (1.7 rem from 48 rem wide), section 1 rem, labels
0.85–0.9 rem. Weights 400 / 600 / 700 only. Times and dates use tabular numerals.

## Components

- **Appointment card** (`booking/_apcard.html`): the signature element. Olive date tile (weekday, day
  number, month) beside the time in large numerals, then service · doctor, patient, status pill.
  Cancelled: tile turns grey, time struck through, clay pill. Used on details, confirmation, cancel and
  reschedule pages.
- **Grouped list** (`.list` / `.row`): one bordered surface with dividers, chevron at the end (mirrored
  in RTL). Never a grid of separate cards.
- **Progress**: four segments; done = sage, current = sea; on phones only the current step is named.
- **Day strip / time grid**: day chips scroll horizontally; selected day = sea fill. Time buttons are
  neutral with a strong border, sea on hover/press.
- **Buttons**: primary = sea fill; secondary = surface with border; destructive = clay fill only on the
  final confirmation, otherwise a quiet clay text button.
- **Staff shell** (≥ 1024 px): a full-height olive column holds the clinic mark and the navigation
  (icons as CSS masks, current page in a lighter fill, "+" add links); the work area sits on the ground
  with a top row (waiting-room chip at the start, user links at the end) and content on cards (10 px
  radius, hairline border, faint shadow). Done in CSS over Django's own markup (`#header`, `#main` become
  `display: contents` inside a grid); below 1024 px Django's standard responsive layout applies.
- **Staff home ("Today")**: date as the title with a one-line summary, shortcut buttons, then cards:
  next patients, waiting room (queue number, waiting time), doctors today. Staff without appointment
  access get Django's app list.
- **Status chip**: pill with a dot in the status tint (list, home). **Initials circle** beside names.
- **Sign-in**: two panels from 900 px: olive panel with the clinic mark, today's date as the sand date
  tile (the patient pages' signature) and one factual line; the form on the ground. No slogan, no
  illustration. On phones: a single card with the olive header.
- **Calendar**: timetable rhythm (stronger line every hour), sticky doctor header, segmented
  previous/today/next control, status tints as above. Each column header shows its appointment count. On today's
  day view a clay line marks the current time (the row label turns clay without JavaScript).
- **Waiting time**: "waiting 12 min" in the arrived (sand) ink, on calendar cards and in the list's
  queue column. Rendered by the server, kept current by `static/js/calendar_live.js`.
- **Segmented tabs** (`.seg-tabs`): All / Expected / Waiting / Seen with counts above today's list;
  the current tab is sea-filled. Same shape as the calendar's previous/today/next control.

## Rules

- JavaScript: only small local files that enhance a page that already works without them
  (`calendar_live.js`, `login.js` show/hide password, `print.js`). No inline scripts (CSP `script-src 'self'`).
- Icons: inline SVG, 2 px stroke, round caps (Lucide-style), `aria-hidden`. Never emoji or Unicode glyphs.
- Motion: colour transitions of 150 ms on hover only; none with `prefers-reduced-motion`.
- Focus: 3 px sea ring at 45 % opacity, offset 2 px, on every interactive element.
- RTL: logical properties only (`margin-inline-start`, `border-inline-start`, ...); directional icons
  mirror with `[dir="rtl"] ... { transform: scaleX(-1) }`; phone numbers and times stay `dir="ltr"`.
- No eyebrow labels above headings, no gradient text, no glass, no hero metrics, no third-party assets.
