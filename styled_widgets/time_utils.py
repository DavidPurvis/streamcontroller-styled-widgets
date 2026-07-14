"""Pure date/time formatting helpers."""

from __future__ import annotations

from datetime import datetime


def format_clock(moment: datetime, twenty_four_hour: bool, show_seconds: bool) -> tuple[str, str]:
    if twenty_four_hour:
        return moment.strftime("%H:%M:%S" if show_seconds else "%H:%M"), ""
    text = moment.strftime("%I:%M:%S" if show_seconds else "%I:%M").lstrip("0")
    return text, moment.strftime("%p")


def format_date(moment: datetime, date_format: str) -> tuple[str, ...]:
    value = moment.strftime(date_format or "%a%n%b %d")
    lines = tuple(part.strip() for part in value.splitlines() if part.strip())
    return lines or ("—",)
