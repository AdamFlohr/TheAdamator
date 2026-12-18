"""Render the documentary sequence from a clean working copy."""
from pathlib import Path
import os, subprocess as sp,sys
import adamator_video as video
os.chdir(Path(__file__).resolve().parent)
os.environ.setdefault("OMP_NUM_THREADS","6")
width=int(sys.argv[1]) if len(sys.argv)>1 else 3840
stem=sys.argv[2] if len(sys.argv)>2 else "Mark-Mireles-Reenactment-4K"
master=stem+".mov"
quick=stem+".mp4"
if Path(master).exists() or Path(quick).exists(): raise SystemExit('Choose a new name for this take.')
sp.run(["bash","compile.sh"],check=True)
mov=video.command(master,width)
mp4=video.command(quick,width)
# Both encoders read the identical high-precision frames in one pass.
args=mov+mp4[mp4.index('-vf'):]
with sp.Popen(["./film",str(width),"0","192"],stdout=sp.PIPE) as render:
    sp.run(args,stdin=render.stdout,check=True)
    if render.wait(): raise RuntimeError("Scene render failed")
for output in (master,quick):
    video.verify(output,width,192)
