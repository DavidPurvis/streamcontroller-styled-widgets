from datetime import datetime

from styled_widgets.time_utils import format_clock, format_date

MOMENT = datetime(2026, 7, 13, 17, 4, 9)


def test_fixed_clock_formats() -> None:
    assert format_clock(MOMENT, True, False) == ("17:04", "")
    assert format_clock(MOMENT, True, True) == ("17:04:09", "")
    assert format_clock(MOMENT, False, False) == ("5:04", "PM")
    assert format_clock(MOMENT, False, True) == ("5:04:09", "PM")


def test_fixed_date_format_and_stacking() -> None:
    assert format_date(MOMENT, "%Y-%m-%d") == ("2026-07-13",)
    assert format_date(MOMENT, "%a%n%b %d") == ("Mon", "Jul 13")


def test_render_state_tuple_only_changes_with_display() -> None:
    first = (*format_clock(MOMENT, True, False), False)
    same_minute = (*format_clock(MOMENT.replace(second=45), True, False), False)
    next_minute = (*format_clock(MOMENT.replace(minute=5), True, False), False)
    assert first == same_minute
    assert first != next_minute
