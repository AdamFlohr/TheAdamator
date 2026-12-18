import numpy as np
from PIL import Image,ImageFont,ImageDraw
def fabric(c,w,h):
 y,x=np.indices((h,w))
 thread=np.sin(x*2.06)*2+np.cos(y*1.52)*2+np.sin(x*1.55+y*.72)*2+np.random.default_rng(233).normal(0,2.7,(h,w))
 return Image.fromarray(np.clip(thread[:,:,None]+np.array(c),0,255).astype('uint8'))
plate=fabric([24,29,36],1024,288)
p=ImageDraw.Draw(plate)
for i in range(16,1009,15):
 for j in [12,275]:p.line((i,j,i+7,j),fill=(97,95,93),width=3)
p.rounded_rectangle((3,3,1020,284),13,outline=(73,79,82),width=4)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',245)
p.text((505,139),'POLICE',(221,216,199),font,anchor='mm',stroke_width=3)
plate.save('plate.png')
fabric([45,55,67],512,512).save('twill.png')
