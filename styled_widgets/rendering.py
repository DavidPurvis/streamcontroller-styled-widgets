"""Shared Pillow rendering for Styled Widgets actions."""

from __future__ import annotations

import math
from collections.abc import Sequence

from PIL import Image, ImageDraw, ImageFont

BACKGROUND = (9, 12, 18, 255)
BORDER = (218, 225, 236, 255)
PRIMARY = (235, 239, 247, 255)
MUTED = (145, 155, 170, 255)
BLUE = (75, 165, 255, 255)
YELLOW = (255, 204, 70, 255)
RED = (230, 75, 75, 255)
CYAN = (95, 210, 225, 255)

CARD_INSET = 5
CARD_RADIUS = 12
KEY_CENTER_X = 50
DIAL_CENTER_X = 100
PRIMARY_Y = 40
SECONDARY_Y = 69


def dimensions(is_dial: bool) -> tuple[int, int]:
    return (200, 100) if is_dial else (100, 100)


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ("DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def canvas(
    is_dial: bool, border: tuple[int, int, int, int] = BORDER
) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGBA", dimensions(is_dial), BACKGROUND)
    draw = ImageDraw.Draw(image)
    width, height = image.size
    draw.rounded_rectangle(
        (
            CARD_INSET,
            CARD_INSET,
            width - CARD_INSET - 1,
            height - CARD_INSET - 1,
        ),
        radius=CARD_RADIUS,
        outline=border,
        width=3,
    )
    return image, draw


def status_card(state: str, message: str, is_dial: bool) -> Image.Image:
    colors = {"loading": YELLOW, "setup": BLUE, "offline": RED, "error": RED}
    labels = {"loading": "…", "setup": "SET", "offline": "OFF", "error": "ERR"}
    image, draw = canvas(is_dial, colors.get(state, MUTED))
    width, _ = image.size
    draw.text(
        (width // 2, PRIMARY_Y),
        labels.get(state, "ERR"),
        font=font(25 if is_dial else 22),
        fill=PRIMARY,
        anchor="mm",
    )
    draw.text(
        (width // 2, SECONDARY_Y),
        message[:25 if is_dial else 14],
        font=font(11 if is_dial else 9),
        fill=MUTED,
        anchor="mm",
    )
    return image


def _cloud(draw: ImageDraw.ImageDraw, x: int, y: int, scale: float, color=PRIMARY) -> None:
    draw.ellipse((x, y + 10 * scale, x + 31 * scale, y + 35 * scale), fill=color)
    draw.ellipse((x + 17 * scale, y, x + 52 * scale, y + 35 * scale), fill=color)
    draw.rounded_rectangle(
        (x + 5 * scale, y + 17 * scale, x + 60 * scale, y + 38 * scale),
        radius=int(8 * scale),
        fill=color,
    )


def draw_weather_glyph(
    draw: ImageDraw.ImageDraw,
    kind: str,
    is_day: bool,
    center: tuple[int, int],
    scale: float = 1.0,
) -> None:
    """Draw a compact semantic weather glyph without external assets."""
    cx, cy = center
    if kind in {"clear", "partly_cloudy"}:
        if is_day:
            radius = int(14 * scale)
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=YELLOW)
            for angle in range(0, 360, 45):
                a = math.radians(angle)
                draw.line(
                    (
                        cx + math.cos(a) * 19 * scale,
                        cy + math.sin(a) * 19 * scale,
                        cx + math.cos(a) * 25 * scale,
                        cy + math.sin(a) * 25 * scale,
                    ),
                    fill=YELLOW,
                    width=max(2, int(3 * scale)),
                )
        else:
            radius = int(16 * scale)
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=CYAN)
            draw.ellipse(
                (cx - 7 * scale, cy - 19 * scale, cx + 18 * scale, cy + 8 * scale),
                fill=BACKGROUND,
            )
    if kind != "clear":
        cloud_y = cy - (6 if kind == "partly_cloudy" else 17) * scale
        _cloud(draw, int(cx - 30 * scale), int(cloud_y), scale, MUTED if kind == "fog" else PRIMARY)
    if kind in {"drizzle", "rain", "thunderstorm"}:
        count = 2 if kind == "drizzle" else 3
        for offset in range(count):
            x = cx - (count - 1) * 9 * scale + offset * 18 * scale
            draw.line(
                (x, cy + 23 * scale, x - 5 * scale, cy + 34 * scale),
                fill=BLUE,
                width=max(2, int(4 * scale)),
            )
    elif kind == "snow":
        for x in (cx - 15 * scale, cx, cx + 15 * scale):
            draw.text((x, cy + 28 * scale), "•", font=font(max(10, int(16 * scale))), fill=CYAN, anchor="mm")
    elif kind == "fog":
        for y in (cy + 22 * scale, cy + 31 * scale):
            draw.line((cx - 27 * scale, y, cx + 27 * scale, y), fill=MUTED, width=3)
    if kind == "thunderstorm":
        draw.polygon(
            (
                (cx + 2 * scale, cy + 16 * scale),
                (cx - 8 * scale, cy + 34 * scale),
                (cx, cy + 34 * scale),
                (cx - 4 * scale, cy + 48 * scale),
                (cx + 13 * scale, cy + 27 * scale),
                (cx + 5 * scale, cy + 27 * scale),
            ),
            fill=YELLOW,
        )


def weather_image(
    kind: str,
    is_day: bool,
    temperature: float,
    high: float,
    low: float,
    unit: str,
    is_dial: bool,
) -> Image.Image:
    image, draw = canvas(is_dial, BLUE if is_day else CYAN)
    if is_dial:
        text_x = 132
        draw_weather_glyph(draw, kind, is_day, (48, 42), 0.72)
        draw.text(
            (text_x, 37),
            f"{round(temperature)}°{unit}",
            font=font(27),
            fill=PRIMARY,
            anchor="mm",
        )
        draw.text(
            (text_x, SECONDARY_Y),
            f"H {round(high)}°  L {round(low)}°",
            font=font(12),
            fill=MUTED,
            anchor="mm",
        )
    else:
        draw_weather_glyph(draw, kind, is_day, (KEY_CENTER_X, 32), 0.58)
        draw.text(
            (KEY_CENTER_X, 67),
            f"{round(temperature)}°{unit}",
            font=font(18),
            fill=PRIMARY,
            anchor="mm",
        )
        draw.text(
            (KEY_CENTER_X, 85),
            f"{round(high)}° / {round(low)}°",
            font=font(9),
            fill=MUTED,
            anchor="mm",
        )
    return image


def clock_image(time_text: str, period: str, is_dial: bool) -> Image.Image:
    image, draw = canvas(is_dial, CYAN)
    center_x = DIAL_CENTER_X if is_dial else KEY_CENTER_X
    size = (
        34
        if is_dial and len(time_text) <= 5
        else 26
        if is_dial
        else 24
        if len(time_text) <= 5
        else 17
    )
    y = 49 if not period else PRIMARY_Y
    draw.text(
        (center_x, y), time_text, font=font(size), fill=PRIMARY, anchor="mm"
    )
    if period:
        draw.text(
            (center_x, SECONDARY_Y),
            period,
            font=font(11),
            fill=MUTED,
            anchor="mm",
        )
    return image


def date_image(lines: Sequence[str], is_dial: bool) -> Image.Image:
    image, draw = canvas(is_dial, YELLOW)
    center_x = DIAL_CENTER_X if is_dial else KEY_CENTER_X
    clean = [line for line in lines if line][:3] or ["—"]
    size = (
        22
        if is_dial and len(clean) == 1
        else 17
        if is_dial
        else 16
        if len(clean) <= 2
        else 13
    )
    spacing = 24 if is_dial else 22
    start = 50 - spacing * (len(clean) - 1) / 2
    for index, line in enumerate(clean):
        draw.text(
            (center_x, start + index * spacing),
            line[:28 if is_dial else 13],
            font=font(size),
            fill=PRIMARY if index == 0 else MUTED,
            anchor="mm",
        )
    return image
