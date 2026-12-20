"""Generate the 1280x640 GitHub social preview banner for Echoes of Yesterday."""

from __future__ import annotations

import os
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "social_preview.png"
FONT_DIR = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"


def release_version() -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'(?m)^version\s*=\s*"([^"]+)"', text)
    if not match:
        raise SystemExit("Could not read version from pyproject.toml")
    return match.group(1)

W, H = 1280, 640
BG_TOP = (20, 18, 16)
BG_BOTTOM = (40, 32, 25)
AMBER = (214, 160, 74)
AMBER_DIM = (140, 104, 52)
TEXT = (235, 225, 210)
MUTED = (170, 158, 140)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


def fit_font(text: str, name: str, max_size: int, max_width: int) -> ImageFont.FreeTypeFont:
    size = max_size
    while size > 10:
        f = load_font(name, size)
        if ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return load_font(name, 10)


def rounded_phone(path: Path, height: int, radius: int = 24) -> Image.Image:
    img = Image.open(path).convert("RGB")
    width = round(img.width * height / img.height)
    img = img.resize((width, height), Image.LANCZOS)
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, width - 1, height - 1], radius=radius, fill=255)
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    # amber edge
    d = ImageDraw.Draw(out)
    d.rounded_rectangle([0, 0, width - 1, height - 1], radius=radius, outline=(214, 160, 74, 220), width=2)
    return out


def main() -> None:
    version = release_version()
    canvas = Image.new("RGB", (W, H), BG_TOP)
    d = ImageDraw.Draw(canvas)

    # vertical gradient background
    for y in range(H):
        t = y / (H - 1)
        color = tuple(round(BG_TOP[i] * (1 - t) + BG_BOTTOM[i] * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=color)

    # warm radial glow on right
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([720, -140, 1420, 680], fill=(86, 62, 30))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    canvas = Image.blend(canvas, Image.composite(glow, canvas, glow.convert("L").point(lambda v: min(255, v * 2))), 0.35)
    d = ImageDraw.Draw(canvas)

    # subtle frame line
    d.rounded_rectangle([28, 28, W - 28, H - 28], radius=22, outline=(74, 64, 56), width=1)

    # eyebrow
    eyebrow_font = load_font("segoeuib.ttf", 18)
    d.text((72, 96), f"OPEN-SOURCE  ·  PLAYABLE PROTOTYPE  ·  v{version}", font=eyebrow_font, fill=AMBER_DIM)

    # title
    title_font = fit_font("Echoes of Yesterday", "georgiab.ttf", 72, 600)
    d.text((72, 132), "Echoes of Yesterday", font=title_font, fill=AMBER)

    # tagline wrapped
    tag_font = load_font("segoeui.ttf", 26)
    tagline = "A location-based narrative mystery where your city holds someone else's memories."
    words = tagline.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=tag_font) <= 580:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    y = 248
    for line in lines:
        d.text((72, y), line, font=tag_font, fill=TEXT)
        y += 36

    # body copy
    body_font = load_font("segoeui.ttf", 18)
    d.text((72, y + 14), "Visit real places to unlock 1998 memory fragments.", font=body_font, fill=MUTED)
    d.text((72, y + 42), "Choose comfort, confront, or silence - and shape the ending.", font=body_font, fill=MUTED)

    # pills
    pill_font = load_font("seguisb.ttf", 16)
    pills = ["Python CLI + Browser", "JSON list output", "Unity mobile next"]
    px, py = 72, 520
    for label in pills:
        tw = d.textlength(label, font=pill_font)
        w = round(tw + 34)
        d.rounded_rectangle([px, py, px + w, py + 40], radius=20, fill=(45, 40, 36), outline=AMBER_DIM, width=1)
        d.text((px + 17, py + 9), label, font=pill_font, fill=TEXT)
        px += w + 14

    # url
    url_font = load_font("consola.ttf", 15)
    d.text((72, 588), "ambujbansal.github.io/echoes  ·  github.com/ambujbansal/echoes", font=url_font, fill=AMBER_DIM)

    # phones: map / inbox / AR reveal
    phones = [
        ("00_overview.png", 1080, 470, 95),
        ("02_map.png", 760, 480, 82),
        ("01_inbox.png", 930, 530, 56),
        ("03_ar_reveal.png", 1100, 500, 76),
    ]
    # use first as placeholder? build explicit selection
    selected = [
        ("02_map.png", 745, 86, 470),
        ("01_inbox.png", 900, 56, 528),
        ("03_ar_reveal.png", 1070, 86, 470),
    ]

    # shadows first
    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    rendered: list[tuple[Image.Image, int, int]] = []
    for name, x, y0, h in selected:
        phone = rounded_phone(ROOT / "docs" / "wireframes" / name, h)
        rendered.append((phone, x, y0))
        sd.rounded_rectangle([x + 10, y0 + 16, x + phone.width + 10, y0 + h + 16], radius=24, fill=(0, 0, 0, 160))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(18))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), shadow_layer)
    for phone, x, y0 in rendered:
        canvas.alpha_composite(phone, (x, y0))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(OUT, "PNG", optimize=True)
    print(f"Wrote {OUT} ({W}x{H})")


if __name__ == "__main__":
    main()
