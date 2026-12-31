"""Draw the wajeez mark and write the PWA icons.

The mark is the brand sheet's idea in one tile: a loose, wandering line on top
becomes one short, straight line below. Messy in, lean out.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "web" / "icons"

LIME = (198, 243, 107)
INK = (11, 13, 12)


def draw_mark(size: int, padding: float = 0.0, rounded: bool = True) -> Image.Image:
    scale = 4  # supersample, then downscale for clean edges
    s = size * scale
    image = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    inset = int(s * padding)
    box = (inset, inset, s - inset, s - inset)
    radius = int((box[2] - box[0]) * 0.24) if rounded else 0
    draw.rounded_rectangle(box, radius=radius, fill=LIME)

    left, top, right, bottom = box
    width = right - left
    height = bottom - top
    stroke = max(2, int(width * 0.075))
    cap = stroke // 2

    # the wandering line
    y0 = top + height * 0.40
    amplitude = height * 0.055
    points = []
    for step in range(0, 101):
        t = step / 100
        x = left + width * (0.20 + 0.60 * t)
        y = y0 + math.sin(t * math.pi * 3.0) * amplitude
        points.append((x, y))
    draw.line(points, fill=INK, width=stroke, joint="curve")
    for point in (points[0], points[-1]):
        draw.ellipse([point[0] - cap, point[1] - cap, point[0] + cap, point[1] + cap], fill=INK)

    # the one short straight line
    y1 = top + height * 0.63
    x_start = left + width * 0.28
    x_end = left + width * 0.72
    draw.line([(x_start, y1), (x_end, y1)], fill=INK, width=int(stroke * 1.25))
    for x in (x_start, x_end):
        r = int(stroke * 1.25) // 2
        draw.ellipse([x - r, y1 - r, x + r, y1 + r], fill=INK)

    return image.resize((size, size), Image.LANCZOS)


def main() -> int:
    ICONS.mkdir(parents=True, exist_ok=True)
    draw_mark(192).save(ICONS / "icon-192.png")
    draw_mark(512).save(ICONS / "icon-512.png")
    draw_mark(512, padding=0.14).save(ICONS / "icon-maskable-512.png")
    draw_mark(180).save(ICONS / "apple-touch-icon.png")
    print("wrote 4 icons to", ICONS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
