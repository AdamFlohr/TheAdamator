# The Adamator

A small CPU renderer and reusable AI skill for cinematic documentary graphics, character animation and 4K B-roll. The included chart scene places 30 years of U.S. violent crime rates inside a 3D hall. Its camera moves from a close-up of the bars to a wide shot of the full series.

## Quick start

Use a C++17 compiler, Python 3, Bash, FFmpeg with libx264, and ffprobe. The chart also needs Pillow. Set `CXX` to the compiler executable if the default `c++` is unavailable.

Run these commands from the repository root on macOS or Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install Pillow
mkdir -p renders
python3 assets/hall/render.py 'renders/hall-{frame}.png' --width 960 --still 0 54 110 191
```

Check the framing, then render one second of movement or the full eight-second 4K shot.

```bash
python3 assets/hall/render.py renders/move.mp4 --width 960 --start 48 --frames 24
python3 assets/hall/render.py renders/hall-4k.mp4 --width 3840
```

Videos are silent H.264 at 24 fps. Use a new filename for each take. Set `ADAMATOR_THREADS` to limit the hall renderer's CPU usage.

## Edit a shot

- **Camera and lighting**. In [scene.cpp](assets/hall/scene.cpp), edit `camera()` for framing, `stage()` for geometry and `render()` for lighting and lens effects.
- **Chart data**. See the [source notes](assets/hall/data.md). Keep [rates.hpp](assets/hall/rates.hpp), geometry, scale and [labels](assets/hall/render.py) consistent.
- **Characters**. Start with [starter.cpp](assets/starter.cpp) or the [Bentley scene](assets/bentley.cpp). Use the commands below for matching color and depth clips.

```bash
bash scripts/render.sh assets/bentley.cpp renders/bentley.mp4 8 draft
bash scripts/render.sh assets/bentley.cpp renders/depth.mp4 8 draft 0 depth
```

## Use with an agent

Open this folder in your coding agent and ask it to follow [SKILL.md](SKILL.md). For example, “Keep the hall lighting and try three different camera heights. Show me frame 54 from each before rendering the full shot.”

The source includes Barlow Condensed and DM Sans with their respective [Barlow](assets/hall/barlow-condensed-OFL.txt) and [DM Sans](assets/hall/dm-sans-OFL.txt) font licenses.
