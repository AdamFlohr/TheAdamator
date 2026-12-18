"""Render the hall in the previs engine and typeset the camera-tracked chart."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FPS = 24
COUNT = 192
os.environ.setdefault("OMP_NUM_THREADS", "6")


def fade(frame, start, duration):
    u = min(1, max(0, (frame - start) / duration))
    return u * u * (3 - 2 * u)


def load_fonts(scale):
    def font(family, size):
        return ImageFont.truetype(str(ROOT / (family + ".ttf")), round(scale * size))

    return (
        font("BarlowCondensed_700Bold", 82),
        font("DMSans_400Regular", 28),
        font("DMSans_700Bold", 27),
        font("BarlowCondensed_700Bold", 55),
        font("DMSans_400Regular", 20),
        font("DMSans_400Regular", 22),
    )


def typeset(image, frame, projected, fonts):
    """Positions are measured in 1080p pixels and scaled once for the delivery size."""
    scale = image.width / 1920
    title, subtitle, years, endpoint, footer, ticks = fonts
    layer = Image.new("RGBA", image.size)
    pen = ImageDraw.Draw(layer)
    cream = (250, 246, 232)
    copper = (255, 199, 140)
    silver = (217, 226, 228)

    def text(x, y, value, font, color, opacity, anchor="mt"):
        if opacity <= 0:
            return
        pos = (x * scale, y * scale)
        shadow = (pos[0] + scale, pos[1] + scale * 2)
        pen.text(shadow, value, font=font, anchor=anchor, fill=(7, 14, 18, round(138 * opacity)))
        pen.text(pos, value, font=font, anchor=anchor, fill=(*color, round(255 * opacity)))

    def line(x, y, end_x, end_y, alpha, color=copper):
        coords = (x * scale, y * scale, end_x * scale, end_y * scale)
        pen.line(coords, fill=(*color, round(255 * alpha)), width=max(1, round(2 * scale)))

    heading = fade(frame, 6, 22)
    sub = fade(frame, 16, 21)
    text(1242, 104 + 10 * (1 - heading), "U.S. VIOLENT CRIME RATE", title, cream, heading)
    text(1242, 190 + 8 * (1 - sub), "Estimated offenses per 100,000 people", subtitle, silver, sub)

    # Each column contributes its projected base and crown to the first 120 values.
    for i in (0, 4, 9, 14, 19, 24, 29):
        x, y = projected[i * 4:i * 4 + 2]
        alpha = fade(frame, 93 + i * .52, 15)
        text(x, y + 48, str(1996 + i), years, cream, alpha)
        line(x, y + 13, x, y + 33, alpha * .85)

    for i, value, delay in [(0, "636.6", 110), (29, "327.6", 123)]:
        x, y = projected[i * 4 + 2:i * 4 + 4]
        alpha = fade(frame, delay, 14)
        line(x, y - 12, x, y - 12 - 31 * alpha, alpha)
        text(x, y - 56, value, endpoint, cream, alpha, "mb")

    alpha = fade(frame, 116, 14)
    for index in range(7):
        x, y = projected[120 + index * 2:122 + index * 2]
        x -= 48
        text(x - 19, y, str(index * 100), ticks, silver, alpha, "rm")
        line(x - 8, y, x + 3, y, alpha * .78, silver)

    source = "Source: FBI Uniform Crime Reporting  ·  Reporting changed in 2021"
    text(960, 995, source, footer, silver, fade(frame, 114, 16))
    image.paste(layer, (0, 0), layer)
    return image


def frames(binary, width, start, stop):
    height = width * 9 // 16
    fonts = load_fonts(width / 1920)
    command = [str(binary), str(width), str(start), str(stop)]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as scene:
        for frame in range(start, stop):
            coords = [float(n) * 1920 / width for n in scene.stderr.readline().split()]
            raw = scene.stdout.read(width * height * 3)
            if len(raw) != width * height * 3 or len(coords) != 134:
                raise RuntimeError(f"Incomplete frame {frame}")
            image = Image.frombytes("RGB", (width, height), raw)
            yield typeset(image, frame, coords, fonts)
        if scene.wait():
            raise RuntimeError("Scene renderer failed")


def render_video(binary, width, output):
    command = [
        "ffmpeg", "-loglevel", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{width}x{width * 9 // 16}", "-r", str(FPS), "-i", "-",
        "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-an", "-c:v", "libx264", "-threads", "4", "-preset", "veryfast", "-crf", "16",
        "-movflags", "+faststart", str(output),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for index, image in enumerate(frames(binary, width, 0, COUNT)):
            encoder.stdin.write(image.tobytes())
            if index % 12 == 0:
                print(f"Frame {index + 1} of {COUNT}", flush=True)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg failed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", type=int, choices=[960, 1920, 3840], default=3840)
    parser.add_argument("--still", type=int)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output filename")
    if args.still is not None and not 0 <= args.still < COUNT:
        parser.error(f"Choose a frame from 0 to {COUNT - 1}")
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "hall"
        compiler = [os.environ.get("CXX", "c++"), "-O3", "-ffast-math", "-std=c++17"]
        if os.uname().sysname == "Linux":
            compiler.append("-fopenmp")
        subprocess.run([*compiler, str(ROOT / "scene.cpp"), "-o", str(binary)], check=True)
        if args.still is None:
            render_video(binary, args.width, args.output)
        else:
            for image in frames(binary, args.width, args.still, args.still + 1):
                image.save(args.output)


if __name__ == "__main__":
    main()
