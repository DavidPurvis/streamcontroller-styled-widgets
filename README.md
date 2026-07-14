# Styled Widgets

A StreamController 1.5 plugin providing matching Weather, Digital Clock, and
Date actions for keys and dials. The visual system follows the high-contrast
Razer Battery style: a near-black background, rounded border, bold DejaVu Sans
type, muted supporting text, and semantic accent colors.

## Actions

- **Weather** fetches current conditions and today's high/low from Open-Meteo.
  Configure latitude, longitude, and Celsius or Fahrenheit. Requests run off
  the UI thread, refresh every 15 minutes and on key press, and preserve the
  last successful reading across temporary failures.
- **Digital Clock** supports 12/24-hour time and optional seconds.
- **Date** accepts a Python `strftime` format. Use `%n` for a line break, for
  example `%a%n%b %d`.

All actions render complete RGBA images at 100×100 for keys and 200×100 for
dials. Weather glyphs are drawn locally with Pillow.

## Development

Requires Python 3.11 or newer.

```bash
python -m pip install -e '.[test]'
pytest
```

To copy the plugin into the Flatpak plugin directory, stop StreamController and
run `scripts/install.sh`. The script only writes to
`com_davidp_StyledWidgets`; it does not modify the built-in Weather or Clocks
plugins.
