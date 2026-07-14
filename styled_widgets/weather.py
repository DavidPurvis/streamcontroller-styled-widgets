"""Open-Meteo request construction and strict response parsing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


@dataclass(frozen=True)
class WeatherData:
    code: int
    is_day: bool
    temperature: float
    high: float
    low: float
    unit: str


def weather_kind(code: int) -> str:
    if code == 0:
        return "clear"
    if code in (1, 2, 3):
        return "partly_cloudy"
    if code in (45, 48):
        return "fog"
    if code in (51, 53, 55, 56, 57):
        return "drizzle"
    if code in (61, 63, 65, 66, 67, 80, 81, 82):
        return "rain"
    if code in (71, 73, 75, 77, 85, 86):
        return "snow"
    if code in (95, 96, 99):
        return "thunderstorm"
    return "partly_cloudy"


def coordinates(settings: dict[str, Any]) -> tuple[float, float]:
    try:
        latitude = float(settings.get("latitude", ""))
        longitude = float(settings.get("longitude", ""))
    except (TypeError, ValueError) as exc:
        raise ValueError("Latitude and longitude are required") from exc
    if not -90 <= latitude <= 90:
        raise ValueError("Latitude must be between -90 and 90")
    if not -180 <= longitude <= 180:
        raise ValueError("Longitude must be between -180 and 180")
    return latitude, longitude


def build_params(latitude: float, longitude: float, unit: str) -> dict[str, Any]:
    params: dict[str, Any] = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "weather_code,is_day,temperature_2m",
        "daily": "temperature_2m_max,temperature_2m_min",
        "forecast_days": 1,
        "timezone": "auto",
    }
    if unit.upper() == "F":
        params["temperature_unit"] = "fahrenheit"
    return params


def parse_response(payload: Any, requested_unit: str) -> WeatherData:
    if not isinstance(payload, dict):
        raise ValueError("Response must be an object")
    current = payload.get("current")
    daily = payload.get("daily")
    if not isinstance(current, dict) or not isinstance(daily, dict):
        raise ValueError("Response is missing current or daily weather")
    highs = daily.get("temperature_2m_max")
    lows = daily.get("temperature_2m_min")
    if not isinstance(highs, list) or not highs or not isinstance(lows, list) or not lows:
        raise ValueError("Response is missing daily temperatures")
    try:
        code = int(current["weather_code"])
        is_day_value = int(current["is_day"])
        temperature = float(current["temperature_2m"])
        high = float(highs[0])
        low = float(lows[0])
    except (KeyError, TypeError, ValueError, IndexError) as exc:
        raise ValueError("Response contains invalid weather values") from exc
    if is_day_value not in (0, 1):
        raise ValueError("is_day must be 0 or 1")
    if not all(-150 <= value <= 150 for value in (temperature, high, low)):
        raise ValueError("Temperature is outside a plausible range")
    return WeatherData(code, bool(is_day_value), temperature, high, low, "F" if requested_unit.upper() == "F" else "C")


def fetch_weather(session: Any, settings: dict[str, Any], timeout: float = 8.0) -> WeatherData:
    latitude, longitude = coordinates(settings)
    unit = str(settings.get("unit", "C"))
    response = session.get(
        OPEN_METEO_URL,
        params=build_params(latitude, longitude, unit),
        timeout=timeout,
    )
    response.raise_for_status()
    return parse_response(response.json(), unit)
