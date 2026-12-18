# Hip escape | SMS 001 and SMS 002

[View six frames](SMS-Hip-Escape-Review.png) or [download the packed scene](SMS-Hip-Escape.blend). This is a staged illustration for the Mark Mireles conversation. No actual incident is depicted. The artist inferred the timing and contact between photographed positions.

## Open and review

Use Blender 4.3.2 or a compatible newer release. Open the .blend, use the active camera and scrub the timeline. All four textures are packed. The two armatures, 3D garage, lighting, cameras and camera focus are editable. Use the marker positions to inspect the cuts. Frame 0 is the opening and 191 is the last frame, at 24000/1001 fps. The two characters share 26 bone names and retain their own proportions.

| Frames | Camera and action |
|---|---|
| 0–38 | Wide three-quarter angle. Mark starts on his back under cross-body pressure. |
| 39–88 | Overhead. Mark turns and moves his hips clear. |
| 89–136 | Lower angle. His shin and arms maintain separation as he posts a hand. |
| 137–191 | Widening view as Mark gets upright and opens distance. |

The first two supplied pages, 316 and 317, informed the solo body movement. Pages 318 and 319 informed the positioning of the two characters. The environment, lens moves and timing are creative choices. The images are excluded from this backup. The contacts are hand-posed. Check the elbows, knees and shirt in motion before final delivery. No video export is included for this take.

## Build from source

Run from a fresh copy of the repository root. The scene uses the two Adamator GLBs with a Blender Cycles camera and lighting setup. Python scripts are only needed for rebuilding. Use a new output name for each revision.

```bash
BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
"$BLENDER" -b --factory-startup --disable-autoexec -t 6 --python-exit-code 1 --python scenes/hip-escape/scene.py -- --build --skip --out take02.blend
```

On Linux set BLENDER to the full Blender executable path. Edit pose.py to change the motion, garage.py to change the practical lights or camera, and scene.py for scene assembly. The output is set to 3840 × 2160, 16-bit PNG, Cycles. That setting applies to a future final export. The review frames use a smaller resolution and a light noise filter.

To regenerate individual proofs from the packed scene, run the command below in an empty output folder using an absolute path to the .blend. The repository's proof.py script defaults to 1408 × 792 for review. The board script uses FFmpeg and Inkscape to lay out six frames. Use Barlow Condensed and Inter or compatible fallback fonts.

```bash
"$BLENDER" -b SMS-Hip-Escape.blend --disable-autoexec --python-exit-code 1 --python proof.py -- 12 65 91 114 149 185
python3 board.py
```
