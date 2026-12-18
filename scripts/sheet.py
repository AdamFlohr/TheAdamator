"""Render a technical turnaround directly from a neutral Adamator cache."""
import argparse
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile
from xml.sax.saxutils import escape

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('cache',type=Path)
p.add_argument('output',type=Path)
p.add_argument('--name',required=True)
p.add_argument('--variant',required=True)
p.add_argument('--id',required=True)
p.add_argument('--revision',required=True)
p.add_argument('--height',type=float,required=True,help="Rest height in meters")
p.add_argument('--palette',nargs=6,required=True,help='Six RGB hex values without #')
p.add_argument('--series',default='Strip Mall Sensei')
p.add_argument('--scene',type=Path,default=Path(__file__).resolve().parents[1]/'assets'/'turnaround.cpp')
a=p.parse_args()
if a.output.exists() or a.output.suffix.lower()!='.png' or not a.cache.is_file():
    p.error('Choose an existing rest cache and a fresh PNG output.')
if not 0<a.height<100 or not all(re.fullmatch('[A-Fa-f0-9]{6}',x) for x in a.palette):
    p.error('Check height or the six colors.')
assets=Path(__file__).resolve().parents[1]/'assets'
env=dict(os.environ,ADAMATOR_ACTOR=str(a.cache.resolve()),ADAMATOR_HEIGHT=str(a.height))
with tempfile.TemporaryDirectory(dir=a.output.parent) as work:
    folder=Path(work).resolve()
    exe=folder/'views'
    sp.run([os.getenv('CXX','c++'),'-std=c++17','-O3','-I'+str(assets),a.scene,'-o',exe],check=True)
    for i in range(6):
        crop,scale=('912:2160','616:1460') if i<4 else ('3232:2160','1080:722')
        with sp.Popen([exe,'3840',str(i),str(i+1)],env=env,stdout=sp.PIPE) as render:
            sp.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','3840x2160','-i','-',
                    '-vf',f'crop={crop},scale={scale}:flags=lanczos,setsar=1','-frames:v','1',
                    folder/f'view{i}.png'],stdin=render.stdout,check=True)
            if render.wait(): raise RuntimeError('Turnaround render failed')
    parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="3840" height="2160" viewBox="0 0 3840 2160">']
    ink='#101820'
    ivory='#f4f2eb'
    amber='#efb45a'
    mute='#b2c0c9'
    def rect(x,y,w,h,c):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    def text(x,y,t,size,c=ivory,weight=500,spacing=0,align='start',font='Inter, DejaVu Sans'):
        parts.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="{font}" font-size="{size}" letter-spacing="{spacing}" font-weight="{weight}" text-anchor="{align}">{escape(str(t))}</text>')
    def image(i,x,y,w,h):
        parts.append(f'<image xlink:href="view{i}.png" x="{x}" y="{y}" width="{w}" height="{h}"/>')
    rect(0,0,3840,2160,ink)
    rect(108,76,76,8,amber)
    text(218,92,a.series.upper()+'   /   CHARACTER REFERENCE',33,amber,600,5)
    text(3732,92,a.id.upper()+'    /    REV '+a.revision.upper(),34,amber,600,4,'end')
    text(102,255,a.name.upper(),min(156,3700/max(1,len(a.name))),ivory,700,1,'start','Barlow Condensed, DejaVu Sans')
    text(3732,249,a.variant.upper(),min(58,1500/max(1,len(a.variant))),ivory,500,3,'end')
    for i,label in enumerate(['FRONT','THREE-QUARTER','PROFILE','BACK']):
        x=108+632*i
        image(i,x,318,616,1460)
        text(x+25,377,'0'+str(i+1),30,amber,600,1)
        text(x+90,377,label,29,ivory,600,3)
    image(5,2652,318,1080,722)
    image(4,2652,1056,1080,722)
    rect(108,1850,3624,2,'#465463')
    text(108,1933,'COSTUME & SKIN',29,mute,600,4)
    for i,c in enumerate(a.palette):
        x=108+i*419
        rect(x,1976,112,74,'#62707a')
        rect(x+2,1978,108,70,'#'+c)
        text(x+143,2027,'#'+c.upper(),35,ivory,500,1,'start','DejaVu Sans Mono, monospace')
    text(2652,1933,'REFERENCE HEIGHT',29,mute,600,4)
    text(2652,2034,f'{a.height:.2f} m',61,ivory,600)
    text(3732,1933,'POSE',29,mute,600,4,'end')
    text(3732,2034,'Neutral',61,ivory,600,0,'end')
    parts.append('</svg>')
    layout=folder/'sheet.svg'
    layout.write_text(''.join(parts))
    sp.run(['inkscape',layout,'--export-filename='+str(folder/'sheet.png')],check=True)
    os.link(folder/'sheet.png',a.output)
