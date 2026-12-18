"""Render the hall in The Adamator and typeset the camera-tracked chart."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile
import adamator_video as video

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
COUNT = 192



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


def labels(size, frame, projected, fonts):
    """Positions are measured in 1080p pixels and scaled once for the delivery size."""
    scale = size[0] / 1920
    title, subtitle, years, endpoint, footer, ticks = fonts
    layer = Image.new("RGBA", size)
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
    return layer


def composite48(raw, layer):
    # Preserve the shaded scene at 16 bits per channel. Composite only visible labels.
    import numpy as np
    pixels = np.frombuffer(raw, dtype='<u2').reshape(layer.height, layer.width, 3).copy()
    rgba = np.asarray(layer)
    mask = rgba[:, :, 3] != 0
    ink = rgba[mask].astype(np.uint32)
    alpha = ink[:, 3:]
    pixels[mask] = (pixels[mask] * (255 - alpha) + ink[:, :3] * 257 * alpha + 127) // 255
    return memoryview(pixels).cast('B')


def frames(binary, width, start, stop, hq=False):
    stride = 6 if hq else 3
    height = width * 9 // 16
    fonts = load_fonts(width / 1920)
    command = [str(binary), str(width), str(start), str(stop)]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as scene:
        for frame in range(start, stop):
            coords = [float(n) * 1920 / width for n in scene.stderr.readline().split()]
            raw = scene.stdout.read(width * height * stride)
            if len(raw) != width * height * stride or len(coords) != 134:
                raise RuntimeError(f"Incomplete frame {frame}")
            layer = labels((width, height), frame, coords, fonts)
            if hq:
                yield composite48(raw, layer)
            else:
                image = Image.frombytes("RGB", (width, height), raw)
                image.paste(layer, (0, 0), layer)
                yield image
        if scene.wait():
            raise RuntimeError("Scene renderer failed")


def render_video(binary, width, output, start, stop):
    hq = output.suffix.lower() == ".mov"
    command = video.command(output, width)
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for index, image in enumerate(frames(binary, width, start, stop, hq)):
            encoder.stdin.write(image if hq else image.tobytes())
            if index % 12 == 0:
                print(f"Frame {index + 1} of {stop - start}", flush=True)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("FFmpeg failed")
    video.verify(output, width, stop - start)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path, help="MOV for ProRes 422 HQ, MP4 for H.264, PNG for stills")
    parser.add_argument("--width", type=int, choices=[960, 1920, 3840], default=3840)
    parser.add_argument("--still", type=int, nargs="+", metavar="FRAME",
                        help="One or more frame numbers. For multiple frames use a .png filename with {frame}.")
    parser.add_argument("--start", type=int, default=0, help="First frame of a video excerpt")
    parser.add_argument("--frames", type=int, help="Number of frames in the video excerpt")
    args = parser.parse_args()
    hq = args.output.suffix.lower() == ".mov"
    if args.still and args.output.suffix.lower() != ".png":
        parser.error("Use .png for stills")
    if not args.still and args.output.suffix.lower() not in (".mp4", ".mov"):
        parser.error("Choose .mov for ProRes 422 HQ or .mp4 for H.264")
    if hq:
        try:
            import numpy
        except ImportError:
            parser.error("Install NumPy for high-precision ProRes label compositing")
    stop = COUNT if args.frames is None else args.start + args.frames
    if not 0 <= args.start < stop <= COUNT:
        parser.error(f"Select a valid interval within frames 0 through {COUNT - 1}")
    if args.still:
        if args.start or args.frames is not None:
            parser.error("Use --still alone for images")
        if any(frame < 0 or frame >= COUNT for frame in args.still):
            parser.error(f"Choose frames from 0 to {COUNT - 1}")
        if len(args.still) > 1 and "{frame}" not in args.output.name:
            parser.error("Include {frame} in the filename to render several stills")
        targets = [args.output.with_name(args.output.name.replace("{frame}", f"{f:03}"))
                   for f in args.still]
    else:
        targets = [args.output]
    if len(set(targets)) != len(targets) or any(path.exists() for path in targets):
        parser.error("Choose unique new output filenames")
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "hall"
        compiler = [os.environ.get("CXX", "c++"), "-O3", "-ffast-math", "-std=c++17", "-pthread"]
        if hq:
            compiler.append("-DADAMATOR_RGB48")
        subprocess.run([*compiler, str(ROOT / "scene.cpp"), "-o", str(binary)], check=True)
        # Keep incomplete renders out of the destination and protect concurrent takes.
        for index, target in enumerate(targets):
            with tempfile.TemporaryDirectory(dir=target.parent) as folder:
                staged = Path(folder) / target.name
                if args.still:
                    frame = args.still[index]
                    for image in frames(binary, args.width, frame, frame + 1):
                        image.save(staged)
                else:
                    render_video(binary, args.width, staged, args.start, stop)
                os.link(staged, target)


if __name__ == "__main__":
    main()
