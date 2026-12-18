"""Render the C++ previs shot and composite camera-aligned type and lens diffusion."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FPS = 24
FRAME_COUNT = 192
HERE = Path(__file__).resolve().parent
CREAM = "#f0eeea"
MUTED = "#bac3c9"
COPPER = "#f6c494"
FONT_ROOTS = (HERE / "fonts", Path("/usr/share/fonts/truetype/dejavu"))


def font(filename, size):
    for root in FONT_ROOTS:
        path = root / filename
        if path.exists():
            return ImageFont.truetype(path, size)
    return ImageFont.truetype(filename, size)


def camera_projector(frame, width, height):
    """Match the camera defined in crime.cpp."""
    t = frame / FPS
    fraction = np.clip((t - .27) / (5.85 - .27), 0, 1)
    eased = fraction * fraction * (3 - 2 * fraction)
    start = np.array([-3.46, -18.6, 5.22])
    end = np.array([.08, -17.85, 4.28])
    eye = start * (1 - eased) + end * eased
    forward = np.array([0, 0, 3.73]) - eye
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, [0, 0, 1])
    right /= np.linalg.norm(right)
    up = np.cross(right, forward)
    focal = .955 * width

    def project(x, y, z):
        ray = np.array([x, y, z]) - eye
        depth = np.dot(ray, forward)
        return (
            width * .5 + focal * np.dot(ray, right) / depth,
            height * .5 - focal * np.dot(ray, up) / depth,
        )

    return project


def composite(raw, frame, width, height, fonts):
    image = Image.frombytes("RGB", (width, height), raw)
    # Diffuse the brightest part of the exposure before compositing sharp text.
    half = image.resize((width // 2, height // 2), Image.Resampling.BOX)
    gate = half.convert("L").point(lambda value: max(0, min(255, (value - 105) * 4)))
    highlights = ImageChops.multiply(half, gate.convert("RGB"))
    for radius, gain in ((width / 320, .19), (width / 118, .11)):
        glow = highlights.filter(ImageFilter.GaussianBlur(radius))
        glow = glow.point(lambda value: round(value * gain))
        image = ImageChops.add(image, glow.resize(image.size, Image.Resampling.BILINEAR))

    draw = ImageDraw.Draw(image)
    ratio = width / 1920
    project = camera_projector(frame, width, height)
    title, subtitle, label, mono, endpoint = fonts
    draw.text((302 * ratio, 106 * ratio), "U.S. violent crime rate",
              font=title, fill=CREAM, anchor="lt")
    draw.text((305 * ratio, 191 * ratio), "Estimated offenses per 100,000 people   ·   1996–2025",
              font=subtitle, fill=MUTED, anchor="lt")
    baseline = 1.31
    for rate in range(0, 701, 100):
        pos = project(-5.47, -.02, baseline + rate * .00515)
        draw.text(pos, str(rate), font=mono, fill=MUTED, anchor="rm")
    for year in (1996, 2000, 2005, 2010, 2015, 2020, 2025):
        pos = project(-5.12 + (year - 1996) * .35, -.02, 1.08)
        draw.text(pos, str(year), font=mono, fill=CREAM, anchor="mt")
    for year, value in ((1996, 636.6), (2025, 327.6)):
        pos = project(-5.12 + (year - 1996) * .35, -.225, baseline + value * .00515 + .135)
        draw.text(pos, f"{value:.1f}", font=endpoint, fill=COPPER, anchor="mb")

    draw.text((305 * ratio, 951 * ratio), "Source: FBI Uniform Crime Reporting. Reporting changed in 2021.",
              font=label, fill=MUTED, anchor="lt")
    return image


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", type=int, choices=(960, 1920, 3840), default=1920)
    parser.add_argument("--still", type=int, metavar="FRAME")
    args = parser.parse_args()
    width = args.width
    height = width * 9 // 16
    fonts = [font(filename, round(size * width / 1920)) for filename, size in (
        ("DejaVuSans-Bold.ttf", 65), ("DejaVuSans.ttf", 24),
        ("DejaVuSans.ttf", 19), ("DejaVuSansMono.ttf", 18),
        ("DejaVuSansMono-Bold.ttf", 25),
    )]
    start = args.still if args.still is not None else 0
    stop = start + 1 if args.still is not None else FRAME_COUNT
    if not 0 <= start < FRAME_COUNT:
        parser.error(f"still frame must be 0 to {FRAME_COUNT - 1}")
    with tempfile.TemporaryDirectory() as temp:
        executable = str(Path(temp) / "scene")
        subprocess.run(["c++", "-std=c++17", "-O3", str(HERE / "crime.cpp"), "-o", executable], check=True)
        with subprocess.Popen([executable, str(width), str(start), str(stop)], stdout=subprocess.PIPE) as renderer:
            if args.still is not None:
                raw = renderer.stdout.read(width * height * 3)
                composite(raw, start, width, height, fonts).save(args.output)
            else:
                command = ["ffmpeg", "-v", "error", "-nostdin", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{width}x{height}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", str(args.output)]
                with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
                    for frame in range(start, stop):
                        raw = renderer.stdout.read(width * height * 3)
                        if len(raw) != width * height * 3:
                            raise RuntimeError(f"Renderer stopped before frame {frame}.")
                        encoder.stdin.write(composite(raw, frame, width, height, fonts).tobytes())
                    encoder.stdin.close()
                    if encoder.wait():
                        raise RuntimeError("FFmpeg encoding failed.")
            if renderer.wait():
                raise RuntimeError("Scene renderer failed.")


if __name__ == "__main__":
    main()
