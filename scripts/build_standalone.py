"""Build one self-contained HTML file: web/wajeez.html

Useful when there is nowhere to host it: the file opens from a phone, from an
email attachment, or from a USB stick, and still runs entirely offline.
"""

from __future__ import annotations

import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"


def strip_module(source: str) -> str:
    source = re.sub(r"^\s*import[^;]+;\s*$", "", source, flags=re.MULTILINE)
    source = re.sub(r"^export\s+", "", source, flags=re.MULTILINE)
    return source


def main() -> int:
    html = (WEB / "index.html").read_text(encoding="utf-8")
    css = (WEB / "styles.css").read_text(encoding="utf-8")
    data = strip_module((WEB / "data.js").read_text(encoding="utf-8"))
    engine = strip_module((WEB / "wajeez.js").read_text(encoding="utf-8"))
    app = strip_module((WEB / "app.js").read_text(encoding="utf-8"))

    # fonts go in as data URIs so the single file needs nothing next to it
    fonts_css = (WEB / "fonts.css").read_text(encoding="utf-8")
    for font in sorted((WEB / "fonts").glob("*.woff2")):
        encoded = base64.b64encode(font.read_bytes()).decode("ascii")
        fonts_css = fonts_css.replace(
            f"url('fonts/{font.name}')",
            f"url(data:font/woff2;base64,{encoded})",
        )

    html = html.replace('<link rel="manifest" href="manifest.webmanifest">', "")
    html = html.replace('<link rel="stylesheet" href="fonts.css">', "")
    html = html.replace('<link rel="stylesheet" href="styles.css">', f"<style>\n{fonts_css}\n{css}\n</style>")
    bundle = f"<script>\n{data}\n{engine}\n{app}\n</script>"
    html = html.replace('<script type="module" src="app.js"></script>', bundle)
    out = WEB / "wajeez.html"
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out} ({len(html.encode('utf-8')) // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
