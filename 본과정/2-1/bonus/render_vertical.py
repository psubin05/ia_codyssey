"""Render a 9:16 cut using the same storyboard images and audio."""
from __future__ import annotations
import math
import subprocess
from pathlib import Path
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BONUS = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUTPUT = BONUS / "\uad11\uace0_\uc18c\ub9ac\ub530\ub77c_\uc138\ub85c\ud615.mp4"
W, H, FPS = 720, 1280, 24
NAVY = (31, 64, 83, 255)
TEAL = (27, 133, 167, 255)
FONT = "C:/Windows/Fonts/malgun.ttf"
FONT_BOLD = "C:/Windows/Fonts/malgunbd.ttf"

def face(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)

def source(name):
    image = Image.open(ASSETS / name).convert("RGB")
    factor = max(1280 / image.width, 720 / image.height)
    image = image.resize((round(image.width * factor), round(image.height * factor)), Image.Resampling.LANCZOS)
    left = (image.width - 1280) // 2
    top = (image.height - 720) // 2
    return image.crop((left, top, left + 1280, top + 720))

MAP = source("scene01_map_v1.png")
CARDS = source("scene02_cards_v1.png")
BEACH = source("scene03_beach_v2.png")

def crop_vertical(image, left):
    return image.crop((left, 0, left + 405, 720)).resize((W, H), Image.Resampling.LANCZOS)

def centered(draw, text, y, size, color=NAVY, bold=False):
    font = face(size, bold)
    bb = draw.textbbox((0, 0), text, font=font)
    draw.text(((W - (bb[2] - bb[0])) / 2, y), text, font=font, fill=color)

def frame(i):
    t = i / FPS
    if t < 2:
        base = crop_vertical(MAP, 438).convert("RGBA")
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle((45, 94, 675, 222), radius=39, fill=(255, 251, 241, 229))
        centered(d, "\uc5b4\ub514\ub85c \ub5a0\ub098\uc9c0?", 108, 60, bold=True)
        return Image.alpha_composite(base, layer).convert("RGB")
    if t < 5:
        base = Image.new("RGBA", (W, H), (220, 240, 250, 255))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle((45, 43, 675, 151), radius=33, fill=(255, 251, 241, 231))
        centered(d, "\ub4e3\uace0 \uc2f6\uc740 \uc18c\ub9ac\ub97c", 51, 43, bold=True)
        centered(d, "\uace8\ub77c\uc694", 102, 41, bold=True)
        base = Image.alpha_composite(base, layer)
        rects = [(38, 165, 432, 566), (445, 165, 835, 566), (849, 165, 1240, 566)]
        for row, (rect, label) in enumerate(zip(rects, ("\ud30c\ub3c4", "\uc232", "\ube44"))):
            tile = CARDS.crop(rect).resize((275, 280), Image.Resampling.LANCZOS)
            y = 189 + row * 337
            base.alpha_composite(tile.convert("RGBA"), (45, y))
            d = ImageDraw.Draw(base)
            d.rounded_rectangle((365, y + 84, 669, y + 192), radius=30, fill=(255, 251, 241, 235))
            d.text((415, y + 95), label, font=face(64, True), fill=NAVY)
        selected = max(0, min(1, (t - 2.45) / 0.65))
        if selected:
            d = ImageDraw.Draw(base)
            d.rounded_rectangle((40, 184, 325, 474), radius=40, outline=(37, 149, 192, round(230 * selected)), width=8)
        return base.convert("RGB")
    base = crop_vertical(BEACH, 85).convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    wave_y = 780 + 11 * math.sin((t - 5) * 2.0)
    d.line([(x, wave_y + 8 * math.sin(x / 48 + (t - 5) * 2.4)) for x in range(0, W + 1, 10)],
           fill=(255, 255, 246, 130), width=7)
    d.rounded_rectangle((34, 850, 686, 1213), radius=40, fill=(255, 251, 241, 231))
    centered(d, "\uc18c\ub9ac\ub530\ub77c", 886, 83, TEAL, True)
    d.line((96, 998, 624, 998), fill=(105, 166, 186, 160), width=2)
    centered(d, "\uac15\ub989 \uacbd\ud3ec\ud574\ubcc0", 1020, 49, NAVY, True)
    centered(d, "\ud30c\ub3c4 \uac00\uae4c\uc774 \uac77\ub294 \uc5ec\ud589", 1092, 33)
    centered(d, "\uc5ec\ud589\uc9c0\ub97c \ub4e3\uace0 \uace0\ub974\ub2e4", 1161, 27, TEAL)
    return Image.alpha_composite(base, layer).convert("RGB")

def main():
    BONUS.mkdir(exist_ok=True)
    audio = next(ASSETS.glob("music-8s-*.wav"))
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "pipe:0", "-i", str(audio),
           "-filter:a", "volume=25dB", "-t", "8",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", str(OUTPUT)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    for i in range(8 * FPS):
        proc.stdin.write(frame(i).tobytes())
    proc.stdin.close()
    error = proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
    if proc.wait():
        raise RuntimeError(error)
    print(OUTPUT)

if __name__ == "__main__":
    main()

