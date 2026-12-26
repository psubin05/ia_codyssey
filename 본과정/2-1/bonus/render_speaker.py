"""Render a bonus speaking scene from Rhubarb's audio-aligned mouth cues."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent.parent
BONUS = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
W, H, FPS = 1280, 720, 24
SCENE_SECONDS = 3.0
SCENE_FRAMES = round(SCENE_SECONDS * FPS)
FONT = "C:/Windows/Fonts/malgun.ttf"
FONT_BOLD = "C:/Windows/Fonts/malgunbd.ttf"

beach = Image.open(ASSETS / "scene03_beach_v2.png").convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
person = Image.open(BONUS / "speaker_illustration.png").convert("RGBA")
person = person.resize((round(person.width * 650 / person.height), 650), Image.Resampling.LANCZOS)
base = beach.convert("RGBA")
base.alpha_composite(person, (40, 70))

mouth_cues = json.loads((BONUS / "speaker_mouth_cues.json").read_text(encoding="utf-8"))["mouthCues"]


def mouth_shape(t: float) -> str:
    for cue in mouth_cues:
        if cue["start"] <= t < cue["end"]:
            return cue["value"]
    return "X"


def animate_mouth(frame: Image.Image, shape: str) -> None:
    if shape in ("X", "A"):
        return
    # Cover only the original lips with a softly feathered skin patch.
    patch = Image.new("RGBA", (72, 36), (249, 214, 184, 255))
    mask = Image.new("L", patch.size, 0)
    ImageDraw.Draw(mask).ellipse((4, 3, 68, 33), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(3))
    frame.paste(patch, (356, 262), mask)
    draw = ImageDraw.Draw(frame)
    sizes = {"B": (44, 7), "C": (45, 13), "D": (41, 20),
             "E": (31, 14), "F": (23, 10), "G": (40, 7), "H": (34, 13)}
    width, height = sizes.get(shape, (40, 9))
    cx, cy = 392, 279
    outer = (cx - width // 2, cy - height // 2, cx + width // 2, cy + height // 2)
    draw.ellipse(outer, fill=(178, 94, 79, 255))
    if shape == "B":
        draw.rounded_rectangle((cx - 17, cy - 1, cx + 17, cy + 2), radius=2,
                               fill=(255, 244, 224, 255))
    else:
        inset = 3 if height > 10 else 2
        draw.ellipse((outer[0] + inset, outer[1] + 2, outer[2] - inset, outer[3] - 2),
                     fill=(92, 50, 53, 255))
        if shape in ("C", "D", "H"):
            draw.arc((cx - width // 2 + 4, cy - height // 2 + 2,
                      cx + width // 2 - 4, cy + 3), 180, 360,
                     fill=(250, 230, 210, 255), width=2)


def render_frame(t: float) -> Image.Image:
    frame = base.copy()
    animate_mouth(frame, mouth_shape(t))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((696, 166, 1216, 516), radius=42,
                        fill=(255, 251, 241, 228))
    d.text((775, 207), "\uc18c\ub9ac\ub530\ub77c", font=ImageFont.truetype(FONT_BOLD, 70), fill=(27, 133, 167))
    d.line((760, 315, 1155, 315), fill=(107, 171, 195, 200), width=3)
    d.text((754, 344), "\uac15\ub989 \uacbd\ud3ec\ud574\ubcc0", font=ImageFont.truetype(FONT_BOLD, 49), fill=(31, 64, 83))
    d.text((773, 426), "\ud30c\ub3c4 \uc18c\ub9ac \ub530\ub77c \ub5a0\ub098\uc694", font=ImageFont.truetype(FONT, 30), fill=(31, 64, 83))
    return Image.alpha_composite(frame, layer).convert("RGB")


def main() -> None:
    out = BONUS / "speaker_scene.mp4"
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    for i in range(SCENE_FRAMES):
        proc.stdin.write(render_frame(i / FPS).tobytes())
    proc.stdin.close()
    error = proc.stderr.read().decode("utf-8", "replace") if proc.stderr else ""
    if proc.wait():
        raise RuntimeError(error)
    for t, name in [(0.04, "speaker_closed.png"), (0.42, "speaker_open.png")]:
        render_frame(t).save(BONUS / name)
    final = BONUS / "\uad11\uace0_\uc18c\ub9ac\ub530\ub77c_\uc778\ubb3c\ub300\uc0ac.mp4"
    source_ad = next(ROOT.glob("*.mp4"))
    speech = BONUS / "speaker_line.wav"
    filters = (
        "[0:v]trim=0:5,setpts=PTS-STARTPTS[v0];"
        "[1:v]setpts=PTS-STARTPTS[v1];"
        "[v0][v1]concat=n=2:v=1:a=0[v];"
        "[2:a]adelay=5000|5000,volume=0.82[speech];"
        "[0:a][speech]amix=inputs=2:duration=first:normalize=0[a]"
    )
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
           "-i", str(source_ad), "-i", str(out), "-i", str(speech),
           "-filter_complex", filters, "-map", "[v]", "-map", "[a]",
           "-t", "8", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium",
           "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", str(final)]
    subprocess.run(cmd, check=True)
    print(final)


if __name__ == "__main__":
    main()
