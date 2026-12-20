"""Generate the short README/launch gameplay GIF from real CLI output.

Runs the local CLI against a throwaway save file and animates the terminal plus
a small state panel showing tokens/completed/ending change.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "demo_walkthrough.gif"
FONT_DIR = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"

W, H = 980, 560
TICK_MS = 100
MAX_LINES = 19

BG = (16, 14, 13)
PANEL = (27, 24, 22)
TITLE_BAR = (38, 33, 29)
PANEL_EDGE = (74, 64, 56)
AMBER = (214, 160, 74)
AMBER_DIM = (150, 110, 60)
TEXT = (235, 225, 210)
MUTED = (165, 153, 137)
GREEN = (136, 200, 136)
BLUE = (128, 174, 224)
RED = (216, 142, 124)
CARD = (36, 31, 27)
CARD_EDGE = (60, 52, 46)


def font(filename: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / filename), size)


F_TERM = font("consola.ttf", 15)
F_TITLE = font("segoeui.ttf", 12)
F_BRAND = font("georgiab.ttf", 18)
F_EYEBROW = font("seguisb.ttf", 11)
F_LABEL = font("seguisb.ttf", 11)
F_ENDING = font("seguisb.ttf", 26)
F_SMALL = font("segoeui.ttf", 12)
F_VALUE = font("seguisb.ttf", 38)
F_CAPTION = font("segoeui.ttf", 11)
F_HINT = font("segoeui.ttf", 13)


def build_palette_ref() -> Image.Image:
    colors = [BG, PANEL, TITLE_BAR, PANEL_EDGE, AMBER, AMBER_DIM, TEXT, MUTED, GREEN, BLUE, RED, CARD, CARD_EDGE]
    ramps = [
        (PANEL, TEXT),
        (PANEL, AMBER),
        (PANEL, MUTED),
        (PANEL, GREEN),
        (PANEL, BLUE),
        (PANEL, RED),
        (BG, PANEL),
    ]
    for start, end in ramps:
        for step in range(1, 6):
            t = step / 6
            colors.append(tuple(round(start[i] * (1 - t) + end[i] * t) for i in range(3)))
    ref = Image.new("RGB", (len(colors), 1))
    ref.putdata(colors)
    return ref.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


PALETTE_IMG = build_palette_ref()


def run_cli(save_path: Path, *args: str) -> list[str]:
    cmd = [sys.executable, str(ROOT / "play.py"), "--save", str(save_path), *args]
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True)
    return result.stdout.rstrip("\n").splitlines()


def colorize(line: str) -> tuple[str, tuple[int, int, int]]:
    if not line:
        return line, TEXT
    if "(completed)" in line:
        return line, GREEN
    if "(unlocked)" in line:
        return line, AMBER
    if "(available)" in line:
        return line, BLUE
    if "(locked_time)" in line:
        return line, MUTED
    if line.startswith("tokens="):
        return line, GREEN
    if line.startswith("- comfort:"):
        return line, BLUE
    if line.startswith("- confront:"):
        return line, RED
    if line.startswith("- silence:"):
        return line, MUTED
    if line.startswith("Choices:") or line.startswith("District:"):
        return line, MUTED
    if line == "---":
        return line, MUTED
    if line.startswith("The Broken Clock"):
        return line, AMBER
    return line, TEXT


def fit_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_width: int, min_size: int = 11) -> ImageFont.FreeTypeFont:
    size = fnt.size
    current = fnt
    while draw.textlength(text, font=current) > max_width and size > min_size:
        size -= 1
        current = font("segoeuib.ttf" if fnt.path.endswith("seguisb.ttf") else Path(fnt.path).name, size)
    return current


class Renderer:
    def __init__(self) -> None:
        self.lines: list[tuple[str, tuple[int, int, int]]] = []
        self.typing: str | None = None
        self.tokens = 0
        self.completed = 0
        self.ending = "preservation"
        self.prev_ending: str | None = None

    def add_command(self, text: str) -> None:
        self.lines.append((f"$ {text}", AMBER))
        self._trim()

    def add_output(self, raw_line: str) -> None:
        text, color = colorize(raw_line)
        self.lines.append((text, color))
        self._trim()
        if raw_line.startswith("tokens="):
            parts = dict(item.split("=", 1) for item in raw_line.split() if "=" in item)
            if "ending" in parts:
                if parts["ending"] != self.ending:
                    self.prev_ending = self.ending
                self.ending = parts["ending"]
            self.tokens = int(parts.get("tokens", self.tokens))
            self.completed = int(parts.get("completed", self.completed))

    def _trim(self) -> None:
        if len(self.lines) > MAX_LINES:
            self.lines = self.lines[-MAX_LINES:]

    def render(self) -> Image.Image:
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)

        # terminal window
        tx1, ty1, tx2, ty2 = 28, 28, 674, 532
        d.rounded_rectangle([tx1, ty1, tx2, ty2], radius=16, fill=PANEL, outline=PANEL_EDGE, width=1)
        d.rounded_rectangle([tx1, ty1, tx2, ty1 + 36], radius=16, fill=TITLE_BAR)
        d.rectangle([tx1 + 1, ty1 + 22, tx2 - 1, ty1 + 36], fill=TITLE_BAR)
        for i, c in enumerate([(196, 92, 76), AMBER, (120, 170, 110)]):
            cx = 48 + i * 22
            d.ellipse([cx, 40, cx + 12, 52], fill=c)
        title = "echoes — local CLI prototype"
        d.text(((tx1 + tx2) / 2 - d.textlength(title, font=F_TITLE) / 2, 38), title, font=F_TITLE, fill=MUTED)

        inner_left = tx1 + 20
        inner_width = tx2 - tx1 - 40
        y = 88
        line_h = 22
        shown = list(self.lines[-MAX_LINES:])
        if self.typing is not None:
            shown = list(self.lines[-(MAX_LINES - 1):]) + [(f"$ {self.typing}", AMBER)]
        for index, (text, color) in enumerate(shown):
            fy = 88 + index * line_h
            if text:
                fnt = F_TERM
                if d.textlength(text, font=fnt) > inner_width:
                    fnt = fit_text(d, text, F_TERM, inner_width)
                d.text((inner_left, fy), text, font=fnt, fill=color)
        if self.typing is not None:
            tw = d.textlength(f"$ {self.typing}", font=F_TERM)
            cy = 88 + (len(shown) - 1) * line_h
            d.rectangle([inner_left + tw + 2, cy + 2, inner_left + tw + 10, cy + 17], fill=AMBER)

        # sidebar
        sx1, sy1, sx2, sy2 = 692, 28, 952, 532
        d.rounded_rectangle([sx1, sy1, sx2, sy2], radius=16, fill=PANEL, outline=PANEL_EDGE, width=1)
        ix = sx1 + 22
        iw = sx2 - sx1 - 44

        d.text((ix, 52), "Echoes of Yesterday", font=F_BRAND, fill=AMBER)
        d.line([(ix, 86), (sx2 - 22, 86)], fill=PANEL_EDGE, width=1)

        d.text((ix, 108), "ENDING TENDENCY", font=F_LABEL, fill=MUTED)
        ef = fit_text(d, self.ending, F_ENDING, iw, min_size=16)
        d.text((ix, 128), self.ending, font=ef, fill=TEXT)
        if self.prev_ending:
            d.text((ix, 168), f"shifted from {self.prev_ending}", font=F_SMALL, fill=AMBER_DIM)

        d.text((ix, 216), "MEMORY TOKENS", font=F_LABEL, fill=MUTED)
        d.text((ix, 236), str(self.tokens), font=F_VALUE, fill=AMBER)
        d.text((ix, 288), "earned by visiting places", font=F_CAPTION, fill=MUTED)

        d.text((ix, 330), "ECHOES COMPLETED", font=F_LABEL, fill=MUTED)
        d.text((ix, 350), str(self.completed), font=F_VALUE, fill=TEXT)
        d.text((ix, 402), "of 5 pilot echoes", font=F_CAPTION, fill=MUTED)

        d.rounded_rectangle([sx1 + 18, 436, sx2 - 18, 512], radius=12, fill=CARD, outline=CARD_EDGE, width=1)
        for i, line in enumerate(["Comfort, confront, or", "silence — every response", "shapes how the story ends."]):
            d.text((sx1 + 32, 450 + i * 18), line, font=F_HINT, fill=MUTED)

        return img


class Recorder:
    def __init__(self) -> None:
        self.renderer = Renderer()
        self.frames: list[Image.Image] = []
        self.durations: list[int] = []

    def capture(self, ticks: int = 1, duration_ms: int | None = None) -> None:
        frame = self.renderer.render()
        p_frame = frame.quantize(palette=PALETTE_IMG, dither=Image.Dither.NONE)
        ms = duration_ms if duration_ms is not None else ticks * TICK_MS
        if self.frames and self.frames[-1].tobytes() == p_frame.tobytes():
            self.durations[-1] += ms
            return
        self.frames.append(p_frame)
        self.durations.append(ms)

    def type_command(self, text: str) -> None:
        self.renderer.typing = ""
        self.capture(2)
        for i in range(2, len(text) + 1, 2):
            self.renderer.typing = text[:i]
            self.capture(1)
        self.renderer.typing = text
        self.capture(2)
        self.renderer.typing = None
        self.renderer.add_command(text)
        self.capture(2)

    def reveal(self, lines: list[str]) -> None:
        for line in lines:
            self.renderer.add_output(line)
            self.capture(1)
        self.capture(5)


def main() -> None:
    if not OUT.parent.exists():
        OUT.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        save_path = Path(tmp) / "gif_save.json"
        rec = Recorder()
        rec.capture(8)

        steps = [
            (("list",), "py play.py list"),
            (("open", "echo_001"), "py play.py open echo_001"),
            (("visit", "echo_001"), "py play.py visit echo_001"),
            (("respond", "echo_001", "comfort"), "py play.py respond echo_001 comfort"),
            (("list",), "py play.py list"),
        ]
        for idx, (args, shown_cmd) in enumerate(steps):
            rec.type_command(shown_cmd)
            rec.reveal(run_cli(save_path, *args))
            if idx == len(steps) - 1:
                rec.capture(30, duration_ms=3000)

    total_ms = sum(rec.durations)
    rec.frames[0].save(
        OUT,
        save_all=True,
        append_images=rec.frames[1:],
        duration=rec.durations,
        loop=0,
        optimize=True,
        disposal=1,
    )
    size_kb = OUT.stat().st_size / 1024
    print(f"Wrote {OUT} ({len(rec.frames)} frames, {total_ms / 1000:.1f}s, {size_kb:.0f} KB)")


if __name__ == "__main__":
    main()
