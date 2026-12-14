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
