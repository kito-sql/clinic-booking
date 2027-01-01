# Design system: "Olive grove and sea" (patient pages) and "Meadow" (staff pages)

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

Patient pages: one family, the platform's UI font (`system-ui`, Segoe UI, Roboto, Noto Sans, Noto Sans Arabic, Tahoma).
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

## Staff side: "Meadow" (decided 2026-12-14)

The staff pages (Django admin, `static/css/admin_theme.css`, `admin_calendar.css`) follow the Meadow
mock-up the clinic chose, with this project's own content. Patient pages keep the olive-and-sea system
above.

- **Palette**: ground `#f4f6f3`, cards `#ffffff` with border `#e2e8e4`, sidebar and titles deep teal
  `#17363a`, actions teal `#2f7a72`, mint `#cfe6dd` / `#e8f2ee`, muted text `#5b6b6c`, current-time
  orange `#c7642a`. Tokens `--m-*` in `admin_theme.css` (light and dark).
- **Type**: Figtree (interface) and Newsreader (page titles, clinic name), self-hosted in
  `static/fonts/` (SIL OFL, `OFL.txt`) and never loaded from Google. Arabic falls back to system fonts.
- **Shell** (≥ 1024 px): fixed deep-teal sidebar with the clinic mark, navigation (20 px icons, active
  item `#2a4e50`) and a user card at the bottom; top bar with the waiting-room chip and the theme
  toggle; content on 16 px-radius cards. Below 1024 px Django's own layout in the same colours.
- **Home ("Today")**: serif date title and summary line, shortcut buttons, four stat cards (appointments
  with a seen bar, expected, waiting, seen), "Next patients" table, the waiting room as the dark
  highlight card, doctors today with initials and status pills.
- **Status pills** (dot + label): booked = white outline, confirmed = blue, arrived = amber,
  completed = grey, no-show = red, cancelled = struck through.
- **Initials circles**: five soft tones chosen from the name, so a person always gets the same colour.
- **Sign-in**: split screen. Left: deep-teal panel with the clinic mark, today's date, "Staff area" and
  one line of what it is for, over Meadow's hills illustration. Right: serif heading, fields with
  icons, show/hide password, teal button, audit note. Phones: the panel becomes a band above the form.
- **Calendar**: separate previous/next buttons, mint "Today" pill, doctor columns with initials and
  appointment counts, rounded blocks in the status tints, orange current-time line.
- **Waiting time**: "waiting 12 min" in amber, kept current by `static/js/calendar_live.js`.
- **Segmented tabs** (`.seg-tabs`): grey track, white current tab, counts in small pills.

## Rules

- JavaScript: only small local files that enhance a page that already works without them
  (`calendar_live.js`, `login.js` show/hide password, `print.js`). No inline scripts (CSP `script-src 'self'`).
- Icons: inline SVG, 2 px stroke, round caps (Lucide-style), `aria-hidden`. Never emoji or Unicode glyphs.
- Motion: colour transitions of 150 ms on hover only; none with `prefers-reduced-motion`.
- Focus: 3 px sea ring at 45 % opacity, offset 2 px, on every interactive element.
- RTL: logical properties only (`margin-inline-start`, `border-inline-start`, ...); directional icons
  mirror with `[dir="rtl"] ... { transform: scaleX(-1) }`; phone numbers and times stay `dir="ltr"`.
- No eyebrow labels above headings, no gradient text, no glass, no hero metrics, no third-party assets.
