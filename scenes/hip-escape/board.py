"""Assemble a six-frame camera review from native, unmodified 3D compositions."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp
from html import escape

def make(out):
    out=Path(out).resolve()
    if out.exists():
        raise FileExistsError(out)
    labels=[(12,'Cross-body pressure'),(65,'Hip escape'),(91,'Creating space'),(114,'Shin frame'),(149,'Getting up'),(185,'Clear of the suspect')]
    with TemporaryDirectory() as d:
        home=Path(d)
        parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2720" height="2840" viewBox="0 0 2720 2840">']
        white='#f3f2ec';gold='#efb45a';dim='#afbdc7'
        def txt(x,y,string,sz,color=white,align='start',weight=500,spacing=0,font='Inter, DejaVu Sans'):
            parts.append(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{sz}" letter-spacing="{spacing}" font-weight="{weight}" text-anchor="{align}" fill="{color}">{escape(string)}</text>')
        def rect(x,y,w,h,c):
            parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
        rect(0,0,2720,2840,'#101820')
        rect(64,59,65,7,gold)
        txt(150,73,'STRIP MALL SENSEI   /   SCENE REVIEW',29,gold,weight=600,spacing=4)
        txt(2656,73,'SEQUENCE  02    /    REV  01',29,gold,'end',600,4)
        txt(60,199,'THE HIP ESCAPE',123,white,'start',700,1,'Barlow Condensed, DejaVu Sans')
        txt(2656,191,'MARK MIRELES    /    THE SUSPECT',34,dim,'end',600,3)
        for i,(t,cap) in enumerate(labels):
            img=home/f'frame-{t}.png'
            vf='format=gbrp16le,bilateral=sigmaS=2.1:sigmaR=.085:planes=7,bilateral=sigmaS=1.3:sigmaR=.067:planes=7,scale=1280:720:flags=lanczos,format=rgb24'
            sp.run(['ffmpeg','-v','error','-i',f'final-{t:03d}.png','-vf',vf,'-frames:v','1',str(img)],check=True)
            x=64+i%2*1312;y=246+i//2*831
            parts.append(f'<image xlink:href="{img.name}" x="{x}" y="{y}" width="1280" height="720"/>')
            txt(x,y+778,f'{i+1:02d}',33,gold,weight=700)
            txt(x+72,y+778,cap,38,weight=600)
            txt(x+1280,y+778,'F '+str(t).zfill(3)+'   /   '+f'{t*1001/24000:.2f} s',27,dim,'end',500,1,'DejaVu Sans Mono, monospace')
        rect(64,2730,2592,2,'#394a56')
        txt(64,2796,'SMS 001    +    SMS 002',29,dim,weight=600,spacing=3)
        txt(2656,2796,'192 FRAMES     /     23.976 FPS     /     16:9',29,dim,'end',600,3)
        parts.append('</svg>')
        src=home/'review.svg'
        src.write_text(''.join(parts))
        sp.run(['inkscape',str(src),'--export-filename='+str(out)],check=True)
if __name__=='__main__':make('SMS-Hip-Escape-Review.png')
