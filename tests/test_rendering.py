from PIL import Image

from styled_widgets.rendering import (
    BACKGROUND,
    clock_image,
    date_image,
    status_card,
    weather_image,
)


def assert_styled_rgba(image: Image.Image, size: tuple[int, int]) -> None:
    assert image.mode == "RGBA"
    assert image.size == size
    assert image.getpixel((0, 0)) == BACKGROUND
    assert image.getbbox() == (0, 0, *size)


def test_key_and_dial_dimensions() -> None:
    for dial, size in ((False, (100, 100)), (True, (200, 100))):
        assert_styled_rgba(clock_image("13:45", "", dial), size)
        assert_styled_rgba(date_image(("MON", "JUL 13"), dial), size)
        assert_styled_rgba(weather_image("clear", True, 23, 27, 18, "C", dial), size)


def test_visual_status_states_are_distinct() -> None:
    cards = [status_card(state, state, False) for state in ("setup", "loading", "offline")]
    assert all(card.size == (100, 100) for card in cards)
    assert len({card.tobytes() for card in cards}) == 3


def test_weather_conditions_and_day_night_differ() -> None:
    kinds = ("clear", "partly_cloudy", "fog", "drizzle", "rain", "snow", "thunderstorm")
    rendered = {
        weather_image(kind, is_day, 20, 25, 15, "C", False).tobytes()
        for kind in kinds
        for is_day in (False, True)
    }
    assert len(rendered) >= len(kinds) + 1
