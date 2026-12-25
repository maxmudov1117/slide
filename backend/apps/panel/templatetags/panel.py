from django import template
from django.utils.html import format_html

register = template.Library()
TONE = {
    "awaiting_payment": "wait", "pending": "wait", "queued": "go", "generating": "go", "review": "wait", "preview": "go", "scheduled": "go",
    "done": "ok", "active": "ok", "confirmed": "ok", "failed": "bad", "rejected": "bad",
}


@register.simple_tag
def chip(status: str, label: str) -> str:
    return format_html('<span class="chip {}">{}</span>', TONE.get(status, ""), label)


@register.filter
def digits(n) -> str:
    """12 345: the groups never break onto the next line."""
    return f"{int(n or 0):,}".replace(",", "\u00a0").replace("-", "−")


@register.filter
def sum_text(n) -> str:
    return f"{digits(n)}\u00a0so‘m"


@register.simple_tag
def icon(name: str) -> str:
    return format_html('<svg class="ic" aria-hidden="true"><use href="#p-{}"/></svg>', name)
