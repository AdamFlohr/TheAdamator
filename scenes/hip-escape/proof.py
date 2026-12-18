"""Render stills only, from the active packed scene."""
import sys
from pathlib import Path
import bpy
s=bpy.context.scene
s.render.resolution_x=1408
s.render.resolution_y=792
s.cycles.samples=48
s.render.use_overwrite=False
for num in sys.argv[sys.argv.index('--')+1:]:
    t=int(num)
    if not s.frame_start<=t<=s.frame_end:
        raise ValueError(t)
    s.frame_set(t)
    out=Path(f'final-{t:03d}.png').resolve()
    if out.exists():
        raise FileExistsError(out)
    s.render.filepath=str(out)
    bpy.ops.render.render(write_still=True)
