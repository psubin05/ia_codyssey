"""Render the 8-second Sorittara concept ad from the generated local assets."""

from __future__ import annotations

import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUTPUT = ROOT / "광고_소리따라.mp4"
WIDTH, HEIGHT, FPS, DURATION = 1280, 720, 24, 8
FONT = Path("C:/Windows/Fonts/malgun.ttf")
FONT_BOLD = Path("C:/Windows/Fonts/malgunbd.ttf")
NAVY = (31, 64, 83, 255)
TEAL = (27, 133, 167, 255)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_BOLD if bold else FONT), size)


def fitted(name: str) -> Image.Image:
    img = Image.open(ASSETS / name).convert("RGB")
    ratio = max(WIDTH / img.width, HEIGHT / img.height)
    size = (round(img.width * ratio), round(img.height * ratio))
    img = img.resize(size, Image.Resampling.LANCZOS)
    left = (img.width - WIDTH) // 2
    top = (img.height - HEIGHT) // 2
    return img.crop((left, top, left + WIDTH, top + HEIGHT))


MAP = fitted("scene01_map_v1.png")
CARDS = fitted("scene02_cards_v1.png")
KLING_CLIP = ASSETS / "scene03_wave_kling_v1.mp4"


def load_clip_frames(path: Path, count: int) -> list[Image.Image]:
    """Decode an AI-generated clip and scale it to the ad size (no cropping)."""
    command = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-i", str(path),
        "-vf", f"scale={WIDTH}:{HEIGHT}:flags=lanczos", "-r", str(FPS),
        "-frames:v", str(count), "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    raw = subprocess.run(command, check=True, capture_output=True).stdout
    size = WIDTH * HEIGHT * 3
    frames = [Image.frombytes("RGB", (WIDTH, HEIGHT), raw[i:i + size])
              for i in range(0, len(raw) - size + 1, size)]
    if len(frames) < count:
        raise RuntimeError(f"{path.name}: expected {count} frames, got {len(frames)}")
    return frames


# Scene 3 uses the Kling image-to-video clip made from scene03_beach_v2.png.
# Its watermark is kept as generated (Kling free plan).
WAVE_FRAMES = load_clip_frames(KLING_CLIP, 3 * FPS)


def centered(draw: ImageDraw.ImageDraw, text: str, y: int, size: int, fill=NAVY, bold=False):
    face = font(size, bold)
    bounds = draw.textbbox((0, 0), text, font=face)
    x = (WIDTH - (bounds[2] - bounds[0])) // 2
    draw.text((x, y), text, font=face, fill=fill)


def render_frame(frame_index: int) -> Image.Image:
    t = frame_index / FPS
    if t < 2:
        # A restrained push into the fork reinforces indecision.
        z = 1 + 0.025 * (t / 2)
        sw, sh = round(WIDTH / z), round(HEIGHT / z)
        left, top = (WIDTH - sw) // 2, (HEIGHT - sh) // 2
        frame = MAP.crop((left, top, left + sw, top + sh)).resize(
            (WIDTH, HEIGHT), Image.Resampling.BICUBIC
        ).convert("RGBA")
        overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        d.rounded_rectangle((355, 68, 925, 176), radius=34, fill=(255, 252, 241, 214))
        centered(d, "어디로 떠나지?", 83, 57, bold=True)
        frame = Image.alpha_composite(frame, overlay)
    elif t < 5:
        frame = CARDS.convert("RGBA")
        overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        d.rounded_rectangle((288, 52, 992, 143), radius=30, fill=(255, 252, 243, 220))
        centered(d, "듣고 싶은 소리를 골라요", 64, 44, bold=True)
        for x, label in [(234, "파도"), (640, "숲"), (1043, "비")]:
            face = font(37, True)
            bb = d.textbbox((0, 0), label, font=face)
            text_width = bb[2] - bb[0]
            d.rounded_rectangle((x - 66, 577, x + 66, 638), radius=25,
                                fill=(255, 252, 244, 228))
            d.text((x - text_width / 2, 580), label, font=face, fill=NAVY)
        progress = max(0.0, min(1.0, (t - 2.45) / 0.65))
        if progress:
            alpha = round(230 * progress)
            d.rounded_rectangle((35, 161, 431, 568), radius=52,
                                outline=(36, 153, 200, alpha), width=10)
            pulse = max(0, 1 - abs((t - 3.25) / 0.55))
            if pulse:
                inset = round(20 * pulse)
                d.rounded_rectangle((35 - inset, 161 - inset, 431 + inset, 568 + inset),
                                    radius=52 + inset,
                                    outline=(61, 169, 210, round(115 * pulse)), width=4)
        frame = Image.alpha_composite(frame, overlay)
    else:
        frame = WAVE_FRAMES[frame_index - 5 * FPS].convert("RGBA")
        overlay = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        d.rounded_rectangle((679, 72, 1210, 510), radius=38,
                            fill=(255, 252, 242, 228))
        d.text((735, 122), "소리따라", font=font(79, True), fill=TEAL)
        d.line((737, 229, 1153, 229), fill=(122, 179, 194, 150), width=2)
        d.text((740, 258), "강릉 경포해변", font=font(49, True), fill=NAVY)
        d.text((741, 327), "파도 가까이 걷는 여행", font=font(34), fill=NAVY)
        d.text((742, 415), "여행지를 듣고 고르다", font=font(28), fill=TEAL)
        frame = Image.alpha_composite(frame, overlay)
    return frame.convert("RGB")


def render_scene(name: str, start_frame: int, count: int) -> Path:
    output = ASSETS / name
    command = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS), "-i", "pipe:0", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", str(output),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdin is not None
    for i in range(start_frame, start_frame + count):
        process.stdin.write(render_frame(i).tobytes())
    process.stdin.close()
    stderr = process.stderr.read().decode("utf-8", "replace") if process.stderr else ""
    if process.wait() != 0:
        raise RuntimeError(stderr)
    return output


def main() -> None:
    # The scene clips are generated assets. The final FFmpeg pass only joins
    # them and adjusts the level of the separately generated Sound recording.
    clips = [
        render_scene("scene01_intro_v1.mp4", 0, 2 * FPS),
        render_scene("scene02_select_v1.mp4", 2 * FPS, 3 * FPS),
        render_scene("scene03_wave_v2.mp4", 5 * FPS, 3 * FPS),
    ]
    audio = next(ASSETS.glob("music-8s-*.wav"))
    command = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error"]
    for clip in clips:
        command.extend(["-i", str(clip)])
    command.extend([
        "-i", str(audio),
        "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0[v];[3:a]volume=25dB[a]",
        "-map", "[v]", "-map", "[a]", "-t", str(DURATION),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", str(OUTPUT),
    ])
    subprocess.run(command, check=True)
    print(OUTPUT)


if __name__ == "__main__":
    main()
