# The Adamator | Mark Mireles

A stylized reenactment for the podcast. The blocking draws on the mount sequence on pages 305 and 306 of the supplied ground grappling chapter. The location, clothing details, lighting and precise timing are creative choices. This is an illustration, not footage of an actual incident or an instructional demonstration.

## Render

Use a C++17 compiler, Python 3, Bash and FFmpeg with ffprobe, libx264, prores_ks and prores_metadata. No internet connection, reference photos or external models are needed. From this folder run

```bash
python3 render.py 960 staging
python3 render.py 3840 final
```

The first command makes smaller checks. The second makes the UHD master and MP4 from one render. Use a fresh output name for each take. An existing file is never replaced by the render script. CXX selects the compiler. OpenMP accelerates rendering when available. The build script can fall back to one thread on Apple Clang. The Linux build was used for the delivered files.

## Edit the scene

The shot runs 192 frames at 24000/1001 fps, or 8.008 seconds, silent. All cameras share one scene clock. Edit `mark.cpp` in a copy of the folder.

| Frames | Camera |
| --- | --- |
| 0–72 | Street level, moving in as the officer settles into the mount |
| 73–114 | Elevated angle, following the hands |
| 115–149 | Tight insert on the cuff closure |
| 150–191 | Focus shifts from the vest to the officer looking up |

The functions `figures()`, `camera()`, `street()` and `develop()` control blocking, framing, location and lens treatment. `human.hpp` supplies stylized anatomy and hand articulation. `previs.hpp` contains the original geometry helpers and `lens.hpp` contains the filtering code. The Adamator's encoder and format checks are in `adamator_video.py`.

To inspect one frame after an edit, run

```bash
bash compile.sh
./film 1920 66 67 | ffmpeg -v error -f rawvideo -pix_fmt rgb48le -s 1920x1080 -i - -frames:v 1 frame66.png
```

The binary accepts width, starting frame, exclusive end frame and an optional frame step. Keep the aspect ratio at 16:9. Use 960, 1920 or 3840 for width.
