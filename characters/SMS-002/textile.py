from math import *
from pathlib import Path
import subprocess
def write(name,w,h,svg):
 Path(name+'.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'+svg+'</svg>')
 subprocess.run(['inkscape',name+'.svg','--export-filename='+name+'.png'],check=True)
red='#c91d2e';dark='#7f1221';w='#f6e4ce'
def blossom(x,y,size):
 g=f'<g transform="translate({x},{y}) scale({size})">'
 for i in range(8):
  g+=f'<ellipse transform="rotate({i*45})" cy="-18" rx="5" ry="9" fill="{w}"/>'
 return g+f'<circle r="6.5" fill="{w}"/></g>'
def paisley(x,y,a):
 g=f'<g transform="translate({x},{y}) rotate({a})">'
 path='M -5 49 C -74 48 -83 -76 20 -89 Q 86 -103 115 -35 C 71 -67 38 -49 44 -10 Q 52 47 -5 49 Z'
 g+=f'<path d="{path}" fill="{red}" stroke="{w}" stroke-width="4"/><path d="{path}" transform="translate(1,-3) scale(.84)" fill="{dark}" stroke="{w}" stroke-width="4.7" stroke-dasharray="4 5"/>'
 g+=blossom(-6,0,1.02)+blossom(9,-45,.48)+blossom(37,-67,.25)
 g+=f'<path d="M -38 -19 Q -37 -45 -8 -55 Q -15 -29 -38 -19" fill="{w}"/>'
 return g+'</g>'
g=f'<rect width="768" height="384" fill="{red}"/>'
for y in [13,371]:
 g+=f'<path stroke="{w}" stroke-width="4" d="M0 {y}H768"/><path stroke="{w}" stroke-width="3" stroke-dasharray="7 6" d="M0 {y+(11 if y<120 else -11)}H768"/>'
for i in range(2):
 x=384*i
 g+=paisley(x+87,153,-24)+paisley(x+289,225,156)
 for u,v,r in [(127,296,1.09),(253,88,1.09),(33,250,.49),(351,134,.49),(192,194,.7),(173,52,.35),(211,332,.35)]:g+=blossom(x+u,v,r)
 for u,v in [(33,62),(350,311),(206,108),(178,276)]:
  g+=f'<path d="M{u} {v-13}l9 13 -9 13 -9 -13z" fill="{w}"/>'
write('bandana',768,384,g)
write('rib',128,128,'<rect width="128" height="128" fill="#edece7"/>'+''.join(f'<rect x="{i}" width="2" height="128" fill="#d3d3ce"/><rect x="{i+2}" width="1" height="128" fill="#fffdf5"/>' for i in range(0,128,8)))
