"""Styled digital clock action."""

from __future__ import annotations

from datetime import datetime

import gi

gi.require_version("Adw", "1")
from gi.repository import Adw

from src.backend.DeckManagement.InputIdentifier import Input
from src.backend.PluginManager.ActionBase import ActionBase

from ...styled_widgets.rendering import clock_image
from ...styled_widgets.time_utils import format_clock


class DigitalClock(ActionBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.has_configuration = True
        self._last_render_state: tuple[str, str, bool] | None = None

    @property
    def is_dial(self) -> bool:
        return isinstance(self.input_ident, Input.Dial)

    def on_ready(self) -> None:
        self.show()

    def on_tick(self) -> None:
        self.show()

    def on_key_down(self) -> None:
        self._last_render_state = None
        self.show()

    def show(self, moment: datetime | None = None) -> None:
        settings = self.get_settings()
        time_text, period = format_clock(
            moment or datetime.now(),
            bool(settings.get("twenty_four_hour", True)),
            bool(settings.get("show_seconds", False)),
        )
        state = (time_text, period, self.is_dial)
        if state == self._last_render_state:
            return
        self._last_render_state = state
        self.set_media(image=clock_image(time_text, period, self.is_dial))

    def get_config_rows(self) -> list:
        settings = self.get_settings()
        self.twenty_four_row = Adw.SwitchRow(title="Use 24-hour time")
        self.seconds_row = Adw.SwitchRow(title="Show seconds")
        self.twenty_four_row.set_active(bool(settings.get("twenty_four_hour", True)))
        self.seconds_row.set_active(bool(settings.get("show_seconds", False)))
        self.twenty_four_row.connect("notify::active", self._on_settings_changed)
        self.seconds_row.connect("notify::active", self._on_settings_changed)
        return [self.twenty_four_row, self.seconds_row]

    def _on_settings_changed(self, *_args) -> None:
        settings = self.get_settings()
        settings["twenty_four_hour"] = self.twenty_four_row.get_active()
        settings["show_seconds"] = self.seconds_row.get_active()
        self.set_settings(settings)
        self._last_render_state = None
        self.show()
