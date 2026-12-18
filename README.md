# The Adamator

A small CPU renderer and reusable AI skill for cinematic documentary graphics, character animation and 4K B-roll. The included chart scene places 30 years of U.S. violent crime rates inside a 3D hall. Its camera moves from a close-up of the bars to a wide shot of the full series.

## Quick start

Use a C++17 compiler, Python 3, Bash, FFmpeg with libx264, and ffprobe. The chart also needs Pillow. Set `CXX` to the compiler executable if the default `c++` is unavailable.

Run these commands from the repository root on macOS or Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install Pillow numpy
mkdir -p renders
python3 assets/hall/render.py 'renders/hall-{frame}.png' --width 960 --still 0 54 110 191
```

Check the framing, then render one second of movement or the full eight-second 4K shot.

```bash
python3 assets/hall/render.py renders/move.mp4 --width 960 --start 48 --frames 24
python3 assets/hall/render.py renders/hall-4k.mp4 --width 3840
```

The current renderer writes silent 23.976 fps video (24000/1001). Choose .mov for Apple ProRes 422 HQ or .mp4 for H.264. Use a new filename for each take. Set `ADAMATOR_THREADS` to limit the hall renderer's CPU usage.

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

## Character library

| Cast | Rest model | Turnaround | Editable construction |
|---|---|---|---|
| SMS 001 · Mark Mireles | [Officer v02](assets/officer-base.glb) | [Sheet](characters/Mark-Character-Sheet-V02.png) | [Build](characters/SMS-001/model.py) |
| SMS 002 · The suspect | [Red bandana v01](assets/suspect-base.glb) | [Sheet](characters/SMS-002-Character-Sheet-V01.png) | [Build](characters/SMS-002/build.py) |

The animated [officer portrait](characters/Mark-Officer-V02.glb) includes the head turn. The first [officer](characters/Officer.glb) remains available. Model build scripts use Blender 4.3.2. Run them in a fresh copy of the corresponding character folder with its textures. The original GLBs are self-contained.

See [character import and sheet instructions](references/characters.md). Use a still or a three-frame strip for composition review before exporting video. Sheet generation uses Inkscape.

## Earlier projects

- [Arrest scene](scenes/arrest) with its original procedural characters and renderer
- [First chart](scenes/chart-original) and [early hall](scenes/hall-original) with their own rendering settings

The current tool lives at the root. The scripts in the earlier projects preserve the formats and timing of the original exports.

## Hip escape

Open the [packed Blender scene](scenes/hip-escape/SMS-Hip-Escape.blend) or view the [six-frame camera review](scenes/hip-escape/SMS-Hip-Escape-Review.png). The [shot notes and rebuild instructions](scenes/hip-escape/README.md) describe the cameras and 192-frame performance.

## Export archive

The [media-2026-12-17 branch](https://github.com/AdamFlohr/TheAdamator/tree/media-2026-12-17/media) contains the seven earlier exports including the original arrest ProRes master. Download that branch separately and run `python3 media/restore.py` in its root to reassemble the files. Each is checked against its original SHA-256 digest. The main branch holds the editable work. The book scans, personal photographs and unrelated project files are excluded.
