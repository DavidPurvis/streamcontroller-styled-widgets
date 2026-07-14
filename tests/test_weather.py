import pytest

from styled_widgets.weather import (
    OPEN_METEO_URL,
    WeatherData,
    build_params,
    coordinates,
    fetch_weather,
    parse_response,
    weather_kind,
)

PAYLOAD = {
    "current": {"weather_code": 2, "is_day": 1, "temperature_2m": 21.6},
    "daily": {"temperature_2m_max": [25.2], "temperature_2m_min": [14.8]},
}


@pytest.mark.parametrize(
    ("code", "kind"),
    [
        (0, "clear"),
        (2, "partly_cloudy"),
        (45, "fog"),
        (55, "drizzle"),
        (63, "rain"),
        (75, "snow"),
        (95, "thunderstorm"),
        (999, "partly_cloudy"),
    ],
)
def test_weather_code_mapping(code: int, kind: str) -> None:
    assert weather_kind(code) == kind


def test_parse_response() -> None:
    assert parse_response(PAYLOAD, "C") == WeatherData(2, True, 21.6, 25.2, 14.8, "C")


@pytest.mark.parametrize(
    "payload",
    [{}, {"current": {}, "daily": {}}, {"current": {"is_day": 7}, "daily": {}}],
)
def test_parse_response_rejects_bad_payload(payload) -> None:
    with pytest.raises(ValueError):
        parse_response(payload, "C")


def test_coordinates_validate_ranges() -> None:
    assert coordinates({"latitude": "51.5", "longitude": "-0.1"}) == (51.5, -0.1)
    with pytest.raises(ValueError):
        coordinates({"latitude": 91, "longitude": 0})


def test_unit_params() -> None:
    metric = build_params(1, 2, "C")
    imperial = build_params(1, 2, "F")
    assert "temperature_unit" not in metric
    assert imperial["temperature_unit"] == "fahrenheit"
    assert metric["daily"] == "temperature_2m_max,temperature_2m_min"


def test_fetch_uses_timeout_and_parses() -> None:
    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return PAYLOAD

    class Session:
        def __init__(self):
            self.call = None

        def get(self, url, **kwargs):
            self.call = (url, kwargs)
            return Response()

    session = Session()
    result = fetch_weather(
        session,
        {"latitude": 40.0, "longitude": -105.0, "unit": "F"},
        timeout=3.5,
    )
    assert result.unit == "F"
    assert session.call[0] == OPEN_METEO_URL
    assert session.call[1]["timeout"] == 3.5
    assert session.call[1]["params"]["temperature_unit"] == "fahrenheit"
