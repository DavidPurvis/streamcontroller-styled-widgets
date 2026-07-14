"""Styled Open-Meteo weather action."""

from __future__ import annotations

import logging
from concurrent.futures import Future, ThreadPoolExecutor
from threading import Timer
from typing import Any

import gi
import requests

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, GLib, Gtk

from src.backend.DeckManagement.InputIdentifier import Input
from src.backend.PluginManager.ActionBase import ActionBase

from ...styled_widgets.rendering import status_card, weather_image
from ...styled_widgets.weather import WeatherData, coordinates, fetch_weather, weather_kind

log = logging.getLogger(__name__)
REFRESH_SECONDS = 15 * 60


class Weather(ActionBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.has_configuration = True
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="styled-weather")
        self._future: Future[WeatherData] | None = None
        self._timer: Timer | None = None
        self._session = requests.Session()
        self._active = False
        self._refresh_pending = False
        self._last_good: WeatherData | None = None
        self._last_render_state: tuple[Any, ...] | None = None
        self._loading_config = False

    @property
    def is_dial(self) -> bool:
        return isinstance(self.input_ident, Input.Dial)

    def on_ready(self) -> None:
        self._active = True
        settings = self.get_settings()
        try:
            coordinates(settings)
        except ValueError:
            self._render_status("setup", "Set location")
        else:
            self._render_status("loading", "Weather")
            self._request_refresh()

    def on_key_down(self) -> None:
        self._last_render_state = None
        self._request_refresh()

    def on_remove(self) -> None:
        self._shutdown()

    def on_disconnect(self) -> None:
        self._shutdown()

    def _shutdown(self) -> None:
        self._active = False
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None
        if self._future is not None:
            self._future.cancel()
        self._executor.shutdown(wait=False, cancel_futures=True)
        self._session.close()

    def _schedule_refresh(self) -> None:
        if not self._active:
            return
        if self._timer is not None:
            self._timer.cancel()
        self._timer = Timer(REFRESH_SECONDS, self._timer_fired)
        self._timer.daemon = True
        self._timer.start()

    def _timer_fired(self) -> None:
        if self._active:
            GLib.idle_add(self._request_refresh)

    def _request_refresh(self) -> None:
        if not self._active:
            return
        if self._future is not None and not self._future.done():
            self._refresh_pending = True
            return
        self._refresh_pending = False
        settings = dict(self.get_settings())
        self._future = self._executor.submit(fetch_weather, self._session, settings)
        self._future.add_done_callback(self._worker_done)

    def _worker_done(self, future: Future[WeatherData]) -> None:
        if not self._active:
            return
        try:
            data = future.result()
        except ValueError as exc:
            GLib.idle_add(self._apply_error, "setup", str(exc))
        except Exception as exc:
            log.warning("Weather refresh failed: %s", exc)
            GLib.idle_add(self._apply_error, "offline", "Using saved data")
        else:
            GLib.idle_add(self._apply_weather, data)

    def _apply_weather(self, data: WeatherData) -> bool:
        if self._active:
            self._last_good = data
            self._render_weather(data)
            self._finish_refresh()
        return False

    def _apply_error(self, state: str, message: str) -> bool:
        if self._active:
            if self._last_good is not None:
                self._render_weather(self._last_good)
            else:
                self._render_status(state, message)
            self._finish_refresh()
        return False

    def _finish_refresh(self) -> None:
        if self._refresh_pending:
            self._request_refresh()
        else:
            self._schedule_refresh()

    def _render_status(self, state: str, message: str) -> None:
        render_state = ("status", state, message, self.is_dial)
        if render_state != self._last_render_state:
            self._last_render_state = render_state
            self.set_media(image=status_card(state, message, self.is_dial))

    def _render_weather(self, data: WeatherData) -> None:
        render_state = ("weather", data, self.is_dial)
        if render_state != self._last_render_state:
            self._last_render_state = render_state
            self.set_media(
                image=weather_image(
                    weather_kind(data.code),
                    data.is_day,
                    data.temperature,
                    data.high,
                    data.low,
                    data.unit,
                    self.is_dial,
                )
            )

    def get_config_rows(self) -> list:
        settings = self.get_settings()
        self._loading_config = True
        self.latitude_row = Adw.EntryRow(title="Latitude")
        self.longitude_row = Adw.EntryRow(title="Longitude")
        self.latitude_row.set_text(str(settings.get("latitude", "")))
        self.longitude_row.set_text(str(settings.get("longitude", "")))
        self.unit_row = Adw.ComboRow(title="Temperature unit")
        self.unit_row.set_model(Gtk.StringList.new(["Celsius", "Fahrenheit"]))
        self.unit_row.set_selected(1 if str(settings.get("unit", "C")).upper() == "F" else 0)
        self.latitude_row.connect("changed", self._on_location_changed)
        self.longitude_row.connect("changed", self._on_location_changed)
        self.unit_row.connect("notify::selected", self._on_unit_changed)
        self._loading_config = False
        return [self.latitude_row, self.longitude_row, self.unit_row]

    def _on_location_changed(self, *_args) -> None:
        if self._loading_config:
            return
        settings = self.get_settings()
        settings["latitude"] = self.latitude_row.get_text().strip()
        settings["longitude"] = self.longitude_row.get_text().strip()
        self.set_settings(settings)
        self._last_render_state = None
        self._request_refresh()

    def _on_unit_changed(self, row, _param) -> None:
        if self._loading_config:
            return
        settings = self.get_settings()
        settings["unit"] = "F" if row.get_selected() == 1 else "C"
        self.set_settings(settings)
        self._last_render_state = None
        self._request_refresh()
