"""Small display helpers shared by the reception calendar and the appointment list."""

from django import template
from django.utils.html import format_html
from django.utils.translation import gettext as _

register = template.Library()


@register.simple_tag
def wait_badge(appointment) -> str:
    """ "waiting 12 min" for a patient who has arrived today, else "".

    The minute count is right when the page is rendered; static/js/calendar_live.js keeps it current
    from data-arrived (Unix time) and data-tpl (the translated text with __M__ for the number).
    """
    minutes = appointment.waiting_minutes
    if minutes is None:
        return ""
    text = _("waiting %(m)s min")
    return format_html(
        '<span class="wait" data-arrived="{}" data-tpl="{}">{}</span>',
        int(appointment.arrived_at.timestamp()), text % {"m": "__M__"}, text % {"m": minutes},
    )


@register.filter
def initials(name: str) -> str:
    """First letters of the first two words: "Hela Mansour" -> "HM". Works for Arabic names too."""
    words = [w for w in str(name).split() if w[:1].isalpha()]
    return "".join(w[0] for w in words[:2]).upper()


@register.simple_tag
def status_chip(appointment) -> str:
    """Status as a small pill with a dot, coloured like the calendar (see DESIGN.md)."""
    return format_html('<span class="chip st-{}">{}</span>', appointment.status, appointment.get_status_display())


@register.simple_tag
def person(name: str) -> str:
    """Name with an initials circle (decorative)."""
    return format_html('<span class="who"><span class="ini" aria-hidden="true">{}</span><span>{}</span></span>',
                       initials(name), name)
