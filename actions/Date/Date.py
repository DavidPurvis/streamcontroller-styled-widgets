"""Styled date action."""

from __future__ import annotations

from datetime import datetime

import gi

gi.require_version("Adw", "1")
from gi.repository import Adw

from src.backend.DeckManagement.InputIdentifier import Input
from src.backend.PluginManager.ActionBase import ActionBase

from ...styled_widgets.rendering import date_image
from ...styled_widgets.time_utils import format_date

DEFAULT_FORMAT = "%a%n%b %d"


class Date(ActionBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.has_configuration = True
        self._last_render_state: tuple[tuple[str, ...], bool] | None = None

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
        date_format = str(self.get_settings().get("format", DEFAULT_FORMAT))
        try:
            lines = format_date(moment or datetime.now(), date_format)
        except (ValueError, OSError):
            lines = ("Invalid", "format")
        state = (lines, self.is_dial)
        if state == self._last_render_state:
            return
        self._last_render_state = state
        self.set_media(image=date_image(lines, self.is_dial))

    def get_config_rows(self) -> list:
        self.format_row = Adw.EntryRow(title="strftime format (%n starts a new line)")
        self.format_row.set_text(str(self.get_settings().get("format", DEFAULT_FORMAT)))
        self.format_row.connect("changed", self._on_format_changed)
        return [self.format_row]

    def _on_format_changed(self, row) -> None:
        settings = self.get_settings()
        settings["format"] = row.get_text() or DEFAULT_FORMAT
        self.set_settings(settings)
        self._last_render_state = None
        self.show()
