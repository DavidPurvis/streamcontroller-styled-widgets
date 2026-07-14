"""Styled Widgets plugin entry point for StreamController 1.5."""

from src.backend.DeckManagement.InputIdentifier import Input
from src.backend.PluginManager.ActionHolder import ActionHolder
from src.backend.PluginManager.ActionInputSupport import ActionInputSupport
from src.backend.PluginManager.PluginBase import PluginBase

from .actions.Date.Date import Date
from .actions.DigitalClock.DigitalClock import DigitalClock
from .actions.Weather.Weather import Weather


class StyledWidgetsPlugin(PluginBase):
    def __init__(self):
        super().__init__()
        self.lm = self.locale_manager
        self.lm.set_to_os_default()

        support = {
            Input.Key: ActionInputSupport.SUPPORTED,
            Input.Dial: ActionInputSupport.SUPPORTED,
            Input.Touchscreen: ActionInputSupport.UNSUPPORTED,
        }
        for action, suffix, locale_key in (
            (Weather, "Weather", "actions.weather.name"),
            (DigitalClock, "DigitalClock", "actions.digital-clock.name"),
            (Date, "Date", "actions.date.name"),
        ):
            self.add_action_holder(
                ActionHolder(
                    plugin_base=self,
                    action_base=action,
                    action_id_suffix=suffix,
                    action_name=self.lm.get(locale_key),
                    action_support=support,
                )
            )

        self.register(
            plugin_name=self.lm.get("plugin.name"),
            github_repo="https://github.com/davidp/streamcontroller-styled-widgets",
            plugin_version="1.0.0",
            app_version="1.5.0-beta.14",
        )
