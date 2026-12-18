import bpy as b, os
from math import *
from mathutils import Vector,Euler,Matrix
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.render.fps=24;scene.render.fps_base=1.001
bones={}
def bone(name,parent,h,t):
 bones[name]=(parent,h,t)
bone('Hips',None,(0,0,.89),(0,0,1.055))
bone('Chest','Hips',(0,0,1.055),(0,0,1.52))
bone('Neck','Chest',(0,0,1.52),(0,0,1.615))
bone('Head','Neck',(0,0,1.615),(0,0,1.845))
for s,k in [(1,'L'),(-1,'R')]:
 bone('Arm.'+k,'Chest',(.202*s,0,1.456),(.277*s,.007,1.148))
 bone('Forearm.'+k,'Arm.'+k,(.277*s,.007,1.148),(.312*s,-.063,.892))
 bone('Hand.'+k,'Forearm.'+k,(.312*s,-.063,.892),(.309*s,-.087,.746))
 bone('Thigh.'+k,'Hips',(.107*s,0,.962),(.118*s,0,.524))
 bone('Shin.'+k,'Thigh.'+k,(.118*s,0,.524),(.142*s,.013,.102))
 bone('Foot.'+k,'Shin.'+k,(.142*s,.013,.102),(.142*s,-.17,.056))
 bone('Thumb.'+k,'Hand.'+k,(.297*s,-.106,.865),(.284*s,-.129,.812))
 for j in range(4):
  bone('Finger%d.'%j+k,'Hand.'+k,(.31*s,-.12+.022*j,.812),(.298*s,-.114+.022*j,.746))
arm=b.data.armatures.new('SMS 002 Rig');rig=b.data.objects.new('SMS 002 | The Suspect',arm)
scene.collection.objects.link(rig);b.context.view_layer.objects.active=rig;rig.select_set(True)
b.ops.object.mode_set(mode='EDIT')
for name,(parent,h,t) in bones.items():
 e=arm.edit_bones.new(name);e.head=h;e.tail=t
 if parent:e.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
mats={}
def material(name,c,texture=None,rough=.62,metal=0.):
 m=b.data.materials.new(name);m.use_nodes=True
 n=m.node_tree.nodes['Principled BSDF']
 n.inputs['Base Color'].default_value=[(int(c[i:i+2],16)/255)**2.2 for i in (0,2,4)]+[1]
 n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
 if texture:
  node=m.node_tree.nodes.new('ShaderNodeTexImage')
  node.image=b.data.images.load(os.path.abspath(texture))
  m.node_tree.links.new(node.outputs[0],n.inputs['Base Color'])
 mats[name]=m

for m,c in dict(skin="bc8363",hair="251f1d",locks="362b24",shade="191719",red="ad292c",redlight="cb3938",edge="842029",seam="db5551",white="edece4",ribbing="deded6",black="171b22",denim="303d4f",fade="38465a",thread="8a7460",sole="ded8c8",button="dec8ad",laces="dcd5c7",leather="332826").items():material(m,c)
material("steel","8d8b86",None,.36,.69)
material("print","ffffff","bandana.png")
material("tank","ffffff","rib.png")
V=[];UV=[];G=[];F=[];M=[]
def vert(p,uv,g):
 V.append(p);UV.append(uv);G.append(g if isinstance(g,dict) else {g:1});return len(V)-1
def poly(v,m):
 F.append(v);M.append(list(mats).index(m))
def shell(rows,m,g,n=24,k=1.,detail=None):
 prev=None
 for j,row in enumerate(rows):
  z,x,y,w,d=row[:5];gg=row[5] if len(row)>5 else g
  ring=[]
  for i in range(n):
   a=tau*i/n
   xx=x+w*copysign(abs(sin(a))**k,sin(a)); yy=y-d*copysign(abs(cos(a))**k,cos(a))
   p=(xx,yy,z) if not detail else detail(xx,yy,z,a)
   ring.append(vert(p,(i/n,(z-rows[0][0])/(rows[-1][0]-rows[0][0])),gg))
  if prev:
   for i in range(n):poly((prev[i-1],prev[i],ring[i],ring[i-1]),m)
  else: poly(tuple(reversed(ring)),m)
  prev=ring
 poly(tuple(ring),m)
def ell(p,r,m,g,n=14,h=8):
 shell([(p[2]+r[2]*sin(a),p[0],p[1],r[0]*cos(a),r[1]*cos(a)) for a in [-1.565+3.13*j/h for j in range(h+1)]],m,g,n)
def block(p,r,m,g,angle=0,bv=.002):
 # Beveled edges
 x,y,z=p;w,d,h=[a*.5 for a in r];t=min(bv,w*.45,d*.45,h*.45)
 def rot(u,v,zz,a):
  return x+(u-x)*cos(angle)-(v-y)*sin(angle),y+(u-x)*sin(angle)+(v-y)*cos(angle),zz
 shell([(z-h,x,y,w-t,d-t),(z-h+t,x,y,w,d),(z+h-t,x,y,w,d),(z+h,x,y,w-t,d-t)],m,g,16,.19,rot)
def line(p,q,r,m,g,n=7):
 v=Vector(q)-Vector(p);v.normalize();u=v.orthogonal().normalized();w=v.cross(u)
 a=[];c=[]
 for j in range(n):
  d=r*(u*cos(tau*j/n)+w*sin(tau*j/n))
  a.append(vert(tuple(Vector(p)+d),(j/n,0),g));c.append(vert(tuple(Vector(q)+d),(j/n,1),g))
 for j in range(n):poly((a[j-1],a[j],c[j],c[j-1]),m)
H='Head';C='Chest';P='Hips';N='Neck'
def face(x,y,z,a):
 f=max(0,cos(a))
 def bell(c,w):return exp(-((z-c)/w)**2)
 bridge=.015*bell(1.686,.012)+.014*bell(1.707,.03)
 y+=f*(.005*bell(1.718,.011)*exp(-((abs(x)-.038)/.025)**2)-bridge*exp(-(x/.016)**2)-.005*bell(1.697,.012)*exp(-((abs(x)-.048)/.021)**2)-.003*bell(1.661,.009)*exp(-(x/.033)**2))
 return (x*(1.045-.13*bell(1.614,.034)),y*1.01-.004*bell(1.615,.024),1.702+(z-1.702)*1.048)
# Integrate each auricle into the skin. All dimensions inside the patch are mm.
profile=[(1.593,.021,-.065,.027),(1.6,.04,-.051,.049),(1.612,.06,-.028,.077),(1.627,.072,-.015,.091),(1.648,.077,-.008,.1),(1.656,.078,-.006,.101),(1.667,.078,-.005,.102),(1.678,.079,-.004,.102),(1.687,.081,-.002,.102),(1.695,.083,-.002,.103),(1.706,.084,-.001,.102),(1.717,.084,.002,.103),(1.724,.085,.002,.106),(1.733,.086,.002,.109),(1.744,.087,.005,.11),(1.756,.086,.006,.109),(1.772,.083,.007,.105),(1.791,.075,.008,.095),(1.808,.063,.009,.08),(1.822,.044,.012,.059),(1.83,.026,.014,.038),(1.834,.005,.014,.008)]
def bezier_distance(u,v,points):
 d=1e4
 for (x,y),(h,k) in zip(points,points[1:]):
  a=h-x; b=k-y
  t=max(0.,min(1.,((u-x)*a+(v-y)*b)/(a*a+b*b)))
  d=min(d,(x+t*a-u)**2+(y+t*b-v)**2)
 return d
def sculpt(x,y,z,a):
 x,y,z=face(x,y,z,a)
 if abs(x)<.064 or abs(y)>.048 or abs(z-1.692)>.045:return (x,y,z)
 v=(z-1.692)*1000
 u=y*1000-.18*v
 def lump(x,y,w,h):
  return exp(-((u-x)/w)**2-((v-y)/h)**2)
 # Broad root and tapered lobe. Helix curls back at the brow end.
 body=7.9*lump(2,4,15,23)+6.8*lump(-.6,-19,8.7,9)
 helix=[(-9,7),(-11,13),(-10,18),(-6,22),(-1,24),(5,24),(10,22),(13,18),(14,12),(13,6),(11,0),(8,-7),(6,-14),(4,-19)]
 contour=4.6*exp(-bezier_distance(u,v,helix)/13.5)
 contour*=min(1.,max(0.,(v+22)/14))*min(1.,max(0.,(u+15)/8+.32))
 crease=-1.25*exp(-bezier_distance(u,v,[(17,20),(18,10),(15,-1),(10,-13),(6,-23)])/12)
 inside=1.98*exp(-bezier_distance(u,v,[(-1,-10),(4,-3),(6,4),(5,9),(1,14)])/13)
 inside-=3.6*lump(-2,0,6.8,8.2)
 flap=2.8*lump(-9,-2,3.8,5)
 return (x+copysign(1,x)*.001*(body+contour+crease+inside+flap),y,z)
# Keep the original outline and densify the side of the head.
angles=[i*tau/72 for i in range(72)]
angles=sorted(angles+[i*tau/72+j*tau/72/7 for i in range(72) if min(abs(i-18),abs(i-54))<=5 for j in range(1,7)])
prev=None
rows=[]
for i,(lo,hi) in enumerate(zip(profile,profile[1:])):
 count=max(1,round((hi[0]-lo[0])/.00105)) if 1.615<lo[0]<1.772 else 8
 for j in range(count):
  t=j/count
  weights=((1-t)**3,4-6*t*t+3*t**3,1+3*t+3*t*t-3*t**3,t**3)
  group=[profile[max(0,min(len(profile)-1,i+k))] for k in (-1,0,1,2)]
  rows.append(tuple(sum(a*b for a,b in zip(q,weights))/6 for q in zip(*group)))
rows.append(profile[-1])
for z,w,y,d in rows:
 ring=[]
 for a in angles:
  x=w*copysign(abs(sin(a))**.93,sin(a))
  yy=y-d*copysign(abs(cos(a))**.93,cos(a))
  ring.append(vert(sculpt(x,yy,z,a),(a/tau,(z-1.59)/.25),H))
 if prev:
  for i in range(len(ring)):poly((prev[i-1],prev[i],ring[i],ring[i-1]),'skin')
 else:poly(tuple(reversed(ring)),'skin')
 prev=ring
poly(tuple(ring),'skin')
# Structured surface and sewing helpers
def grid(func,n,h,m,bone,uv=None,flip=False):
 prev=[]
 for j in range(h+1):
  row=[]
  for i in range(n+1):
   u=i/n;v=j/h;p=func(u,v)
   row.append(vert(p,uv(u,v) if uv else (u,v),bone(p) if callable(bone) else bone))
   if j and i:
    q=(prev[i-1],prev[i],row[i],row[i-1])
    poly(q[::-1] if flip else q,m)
  prev=row
def seam(f,n,r,m,bone):
 for i in range(n):
  p=f(i/n);q=f((i+1)/n)
  line(p,q,r,m,bone(p) if callable(bone) else bone,8)
def ip(t,arr):
 t=min(1.,max(0.,t))*(len(arr)-1); i=min(len(arr)-2,int(t));f=t-i
 return arr[i]*(1-f)+arr[i+1]*f
def skinning(p):
 q=min(1,max(0,(p[2]-1.015)/.155));return {C:q,P:1-q} if 0<q<1 else (P if q<=0 else C)
# Hair mass under the head wrap and a short swept crown.
def hair(u,v):
 a=u*tau
 base=1.731+.019*cos(a)-.051*max(0,-cos(a))+.002*sin(a*22)
 z=base+(1.859-base)*v
 ra=sqrt(max(0,1-(max(0,z-1.742)/.117)**2))
 f=.003*sin(17*a+6*v)+.002*cos(30*a+5*v)
 return ((.091+f)*ra*sin(a)+.008*v,.01-(.117+f)*ra*cos(a),z+.007*ra*v*cos(a))
grid(hair,112,34,'hair',H)
def under(u,v):
 x,y,z=hair(u,0)
 return x*(.64+.36*v),y*(.64+.36*v),z+.009*(1-v)
grid(under,112,6,'hair',H)

# Individual tapered locks along the crown.
for j in range(18):
 def lock(u,v):
  a=tau*(j+.5)/18-.36*v
  z=1.764+.008*cos(j*3)+(.098-.008*cos(j*3))*v
  ra=sqrt(max(.0001,1-(max(0,z-1.746)/.116)**2))
  r=(.004+.012*sin(v*pi)**.65)*ra*(.93+.12*sin(11*j))
  return (.008*v+(.090*ra+r*.62*cos(tau*u))*sin(a)+r*1.45*sin(tau*u)*cos(a),.01-(.114*ra+r*.62*cos(tau*u))*cos(a)+r*1.45*sin(tau*u)*sin(a),z+.005*ra*cos(a)+.005*sin(v*pi)*sin(j*7.5))
 grid(lock,14,18,'locks' if j%3==0 else 'hair',H)
def wrap(u,v):
 a=tau*(u-.5)
 z=1.725+.016*cos(a)+.003*sin(3*a+1)+v*(.056+.006*sin(2*a))
 roll=.003*sin(pi*v)**.55+.0016*sin(v*16+2*sin(a*3))+.0009*sin(a*12+v*6)
 return ((.105-.005*v+roll)*sin(a),.008-(.132-.009*v+roll)*cos(a),z)
grid(wrap,160,32,'print',H,lambda u,v:(5*u+.05,v))
for v in [0,1]:seam(lambda u:wrap(u,v),128,.0015,'red',H)
ell((.012,.137,1.731),(.029,.022,.022),'red',H,26,16)
ell((.013,.149,1.729),(.012,.014,.023),'redlight',H)
for side in (-1,1):
 def tail(u,v):
  width=(.016+.012*sin(v*pi))*(1-.93*v**6)
  return (.01+side*(.064*v+.014*sin(4*v)+width*(2*u-1)),.142+.039*v+.019*sin(4*v)+.009*sin(6*u+4*v),1.729-(.115 if side>0 else .079)*v+.025*v*sin(3*v)+.011*u)
 grid(tail,16,31,'print',H,lambda u,v:(v,.13+.75*u))
# Exposed chest, relaxed crew tank with scoop opening.
shell([(1.235,0,0,.146,.095),(1.33,0,-.004,.171,.115),(1.408,0,-.003,.179,.125),(1.47,0,.0,.16,.114),(1.503,0,0,.142,.087),(1.531,0,0,.095,.071),(1.56,0,0,.077,.073,{C:.6,N:.4}),(1.606,0,.005,.065,.067,{H:.35,N:.65}),(1.653,0,.011,.056,.061,H)],'skin',C,60)
def tank(u,v):
 a=(u-.5)*tau;f=max(0,cos(a))
 z=1.002+v*(.515-.119*f**7-.034*max(0,-cos(a))**4)+.003*sin(a*7)*sin(v*pi)
 t=(z-.982)/.535
 w=ip(t,[.167,.157,.151,.151,.164,.177,.192,.191])
 d=ip(t,[.131,.13,.121,.12,.122,.133,.142,.112])
 warp=.003*sin(39*v+2*sin(5*a))*(1-v)**.6+.0013*sin(11*a+7*v)
 return ((w+warp)*sin(a)*(.83+.17*f**3),-(d+warp)*cos(a)*(.85+.15*f),z-.043*(1-f)*v**3)
grid(tank,144,72,'tank',skinning,lambda u,v:(10*u,6*v))
seam(lambda u:tank(u,1),128,.006,'white',C)
seam(lambda u:tank(u,.98),128,.0016,'ribbing',C)
# Open front with loose vertical folds and an uneven shirttail.
def shirt(u,v):
 t=u*2-1; s=-1 if t<0 else 1
 span=ip(v,[.67,.59,.54,.48,.45,.46,.49,.51,.50,.45,.38,.4,.64,.85])
 a=(pi-abs(t)*(pi-span))*s
 z=.86+.674*v+.025*cos(a*2+.2)*(1-v)**4+.008*sin(a*5)*(1-v)**5+.012*cos(a*2)*v**8
 w=ip(v,[.214,.204,.19,.182,.187,.196,.209,.228,.223,.135])
 d=ip(v,[.166,.163,.156,.152,.149,.148,.156,.169,.162,.114])
 # extra projection for the placket
 fold=.007*sin(13*a+v*4)+.003*sin(19*a+v*13)+.003*sin(8*a-v*10)
 hem=abs(t)**22
 return ((w+fold)*sin(a),-(d+fold)*cos(a)-hem*(.024+.008*sin(8*v))-.009*v-.02*min(0,cos(a))*v**4,z)
grid(shirt,184,84,'red',skinning,flip=True)
for u in [0.,1.]:
 sf=1 if u==0 else -1
 seam(lambda t:shirt(u,t),80,.004,'redlight',skinning)
 seam(lambda t:shirt(u+.009*sf,t),80,.0014,'seam',skinning)
 seam(lambda t:shirt(u+.021*sf,t),80,.002,'edge',skinning)
 for j in range(7):
  x,y,z=shirt(u+.012*sf,.071+.127*j)
  if u==0:
   ell((x,y-.006,z),(.0073,.0035,.0073),'button',skinning((x,y,z)),14,8)
   for h in (-1,1):ell((x+.002*h,y-.0094,z),(.0011,.0006,.0012),'edge',skinning((x,y,z)),7,4)
  else:line((x-.002,y-.004,z-.006),(x-.002,y-.004,z+.006),.0014,'edge',skinning((x,y,z)))
seam(lambda u:shirt(u,0),175,.0027,'edge',P)
seam(lambda u:shirt(u,.014),175,.0012,'redlight',P)
seam(lambda u:shirt(.25+u*.5,.809),96,.0023,'edge',C)
# Folded collar piece with stitched edges.
for s in [-1,1]:
 def lapel(u,v):
  x=ip(v,[.133,.117,.089,.080,.074]);y=ip(v,[-.168,-.16,-.139,-.097,-.048]);z=ip(v,[1.405,1.443,1.488,1.535,1.567])
  xx=ip(v,[.133,.15,.163,.144,.108]);yy=ip(v,[-.168,-.15,-.131,-.087,-.031]);zz=ip(v,[1.405,1.445,1.488,1.533,1.558])
  return (s*(x*(1-u)+xx*u),y*(1-u)+yy*u-.01*sin(u*pi)*v,z*(1-u)+zz*u)
 grid(lapel,14,24,'redlight',C,flip=s<0)
 for u in (0.,1.):seam(lambda v:lapel(u,v),18,.002,'edge',C)
 seam(lambda v:lapel(.92,v),18,.0011,'seam',C)
def nape(u,v):
 a=(u-.5)*4.4
 return ((.116-v*.026)*sin(a),(.103-.011*v)*cos(a),1.505+v*.065-.007*cos(a))
grid(nape,64,8,'red',C,flip=True)
seam(lambda u:nape(u,1),64,.0022,'redlight',C)
# curved shoulder yoke
for s in (-1,1):
 def yoke(u,v):
  x=.066+.131*u
  y=-.082+.171*v
  z=1.548+.012*cos((v-.5)*pi) - .032*u + .004*sin(u*7) - .028*(v-.51)**2*4
  return s*x,y,z
 grid(yoke,20,31,'red',C,flip=s<0)
 seam(lambda u:yoke(u,.69),21,.0014,'redlight',C)

def pocket(u,v):
 x,y,z=shirt(.953-.084*u,.624+v*.167-.022*abs(sin(u*pi))*(1-v))
 return (x+.004,y-.005,z)
grid(pocket,25,18,'red',C)
for u in (0,1):seam(lambda v:pocket(u,v),20,.0016,'edge',C)
for v in (0,1,.92):seam(lambda u:pocket(u,v),24,.0018,'edge' if v!=.92 else 'redlight',C)
shell([(.858,0,.002,.132,.089,P),(.881,0,.0,.145,.115,P),(.906,0,0,.155,.127,P),(.96,0,0,.162,.13,P),(1.014,0,0,.154,.119,P)],'denim',P,54)
shell([(.963,0,0,.17,.137),(.999,0,0,.169,.136)],'leather',P,62)
for s in (-1,1):
 block((s*.062,-.13,.981),(.013,.012,.045),'denim',P,.29*s)
block((0,-.138,.982),(.057,.012,.034),'steel',P)
block((0,-.144,.982),(.045,.004,.022),'leather',P)
line((0,-.148,.982),(.025,-.148,.982),.0021,'steel',P)
seam(lambda t:(.019-.018*t**4,-.131+.0175*t*t,.963-.082*t),12,.0013,'thread',P)
for s,k in [(1,'L'),(-1,'R')]:
 A='Arm.'+k;E='Forearm.'+k;D='Hand.'+k;B='Thigh.'+k;J='Shin.'+k;L='Foot.'+k
 def sleeve(x,y,z,a):
  u=(z-1.12)/.41
  fold=sin(pi*u)*(.004*sin(a*7+u*8)+.004*sin(u*29+2*cos(a*2))+.002*sin(14*a))
  return x+fold*sin(a),y-fold*cos(a),z+.009*sin(pi*u)*cos(a*3-u*7)
 shell([(1.141,.274*s,.008,.071,.074),(1.185,.269*s,.005,.078,.081),(1.21,.267*s,.004,.079,.08),(1.23,.262*s,.004,.072,.074),(1.252,.256*s,0,.08,.078),(1.265,.256*s,0,.079,.088),(1.28,.254*s,0,.074,.078),(1.328,.245*s,0,.078,.087),(1.373,.232*s,0,.081,.092),(1.411,.221*s,0,.087,.093),(1.454,.205*s,0,.097,.101),(1.491,.195*s,0,.09,.094),(1.518,.176*s,0,.071,.075,{A:.68,C:.32}),(1.53,.154*s,.0,.051,.059,{A:.2,C:.8}),(1.535,.129*s,0,.025,.039,C)],'red',A,48,1.,sleeve)
 for j in range(2):
  t=1.107+.044*j
  shell([(t,.277*s,.006,.076,.076),(t+.006,.277*s,.006,.078,.079),(t+.045,.274*s,.006,.082,.084),(t+.052,.274*s,.006,.076,.077)],'redlight' if not j else 'red',A,48,1.,lambda x,y,z,a:(x,y,z+.007*sin(3*a+.6*j)+.004*cos(a)))
  seam(lambda u:(.277*s+.078*sin(tau*u),.006-.079*cos(tau*u),t+.012+.007*sin(3*tau*u+.6*j)+.004*cos(tau*u)),40,.0016,'edge',A)
 shell([(.849,.313*s,-.072,.028,.031),(.911,.31*s,-.06,.031,.035),(.972,.302*s,-.039,.04,.047),(1.049,.29*s,-.012,.052,.059),(1.09,.283*s,0,.054,.057),(1.137,.277*s,.007,.05,.056,{A:.5,E:.5}),(1.187,.266*s,.006,.046,.052,A)],'skin',E,36)
 # Palm, thumb and separately weighted curled fingers
 shell([(.793,.31*s,-.085,.02,.041),(.815,.312*s,-.084,.026,.05),(.85,.312*s,-.077,.029,.045),(.88,.312*s,-.066,.029,.034),(.9,.313*s,-.063,.026,.029,{E:.5,D:.5})],'skin',D,24)
 shell([(.787,.281*s,-.128,.006,.006),(.795,.283*s,-.131,.011,.012),(.821,.294*s,-.125,.014,.015),(.85,.3*s,-.102,.017,.02,D),(.863,.31*s,-.091,.01,.01,D)],'skin','Thumb.'+k,14)
 for j in range(4):
  y=-.12+.022*j;z=.72+[.011,.002,.009,.025][j]
  shell([(z,.294*s,y+.004,.006,.006),(z+.006,.297*s,y+.004,.01,.009),(z+.021,.304*s,y+.003,.01,.01),(.78,.311*s,y,.011,.011),(.806,.313*s,y,.012,.011,D),(.821,.314*s,y,.01,.009,D)],'skin','Finger%d.'%j+k,14)
 # Faded denim and stacked folds around knee and cuff
 def wrinkle(x,y,z,a):
  amp=.0015+.004*exp(-((z-.22)/.085)**2)+.003*exp(-((z-.53)/.05)**2)
  r=amp*(sin(90*z+2*sin(3*a))+cos(7*a+14*z))
  return x+r*sin(a),y-r*cos(a),z+amp*1.8*sin(3*a+z*12)
 jeans=[(.106,.142*s,0,.076,.085),(.123,.142*s,0,.077,.083),(.146,.142*s,0,.074,.08),(.169,.143*s,0,.079,.086),(.188,.14*s,.002,.072,.077),(.205,.14*s,.007,.078,.082),(.227,.139*s,.002,.074,.079),(.266,.137*s,0,.071,.078),(.353,.131*s,.007,.075,.085),(.445,.124*s,.003,.078,.087),(.477,.121*s,.001,.077,.082),(.498,.12*s,-.003,.08,.088,{B:.3,J:.7}),(.514,.119*s,.0,.076,.083,{B:.52,J:.48}),(.543,.117*s,.003,.081,.09,{B:.74,J:.26}),(.566,.115*s,.004,.084,.091,B),(.64,.107*s,.006,.088,.1,B),(.739,.10*s,.004,.091,.108,B),(.838,.091*s,.003,.095,.113,B),(.936,.083*s,.002,.092,.117,{B:.45,P:.55}),(1.,.081*s,0,.084,.105,P)]
 shell(jeans,'denim',J,44,.915,wrinkle)
 for p,q in zip(jeans,jeans[1:]):
  def outer(row):
   z,x,y,w,d=row[:5]
   return wrinkle(x+s*w,y,z,s*pi/2)
  line(outer(p),outer(q),.0021,'thread',p[5] if len(p)>5 else J)
 shell([(.115,.142*s,0,.078,.088),(.123,.142*s,0,.08,.09),(.151,.142*s,0,.08,.087),(.156,.142*s,0,.078,.085)],'fade',J,38,.87)
 # Canvas low tops
 def shoe(x,y,z,a):
  return x,y,z-.051*max(0,-y-.04)*max(0,(z-.041)/.1)/.16
 shell([(.006,.142*s,-.052,.064,.141),(.01,.142*s,-.052,.069,.146),(.034,.142*s,-.052,.069,.146),(.042,.142*s,-.052,.066,.143)],'sole',L,44,.76)
 shell([(.02,.142*s,-.052,.0695,.147),(.024,.142*s,-.052,.0695,.147)],'black',L,44,.76)
 shell([(.039,.142*s,-.052,.066,.144),(.061,.142*s,-.052,.064,.142),(.086,.142*s,-.051,.062,.138),(.103,.142*s,-.042,.059,.125),(.118,.142*s,-.016,.056,.093),(.143,.142*s,.0,.054,.068),(.155,.142*s,.002,.051,.064)],'black',L,44,.77,shoe)
 for j in range(5):
  y=-.151+.017*j;z=.075+j*.011
  for q in [-1,1]:
   ell((.142*s+.028*q,y,z-.002),(.006,.005,.005),'steel',L,10,6)
   line((.142*s+.028*q,y,z),(.142*s-.028*q,y+.011,z+.008),.003,'laces',L)
 line((.203*s,-.097,.06),(.207*s,.024,.081),.005,'red',L)
# Scale rest mesh and armature identically.
floor=min(z for x,y,z in V)
ratio=1.8/(max(z for x,y,z in V)-floor)
def world(p):return (ratio*p[0],ratio*p[1],ratio*(p[2]-floor))
V=[world(p) for p in V]
b.ops.object.mode_set(mode='EDIT')
for name,(parent,h,t) in bones.items():
 e=arm.edit_bones[name];e.head=world(h);e.tail=world(t)
b.ops.object.mode_set(mode='OBJECT')
mesh=b.data.meshes.new('Red overshirt');mesh.from_pydata(V,[],F);mesh.update()
ob=b.data.objects.new('SMS 002 | The Suspect Body',mesh);scene.collection.objects.link(ob)
for m in mats.values():mesh.materials.append(m)
uv=mesh.uv_layers.new()
for poly,mi in zip(mesh.polygons,M):
 poly.material_index=mi;poly.use_smooth=True
 for i in poly.loop_indices:uv.data[i].uv=UV[mesh.loops[i].vertex_index]
groups={k:ob.vertex_groups.new(name=k) for k in bones}
for j,g in enumerate(G):
 for k,w in g.items():groups[k].add([j],w,'REPLACE')
ob.parent=rig;ob.modifiers.new('Skin','ARMATURE').object=rig

for m in mats.values():m.use_backface_culling=False
b.context.view_layer.update()
b.ops.export_scene.gltf(filepath=os.path.abspath('SMS-002-Suspect-V01.glb'),export_format='GLB',export_animations=False,export_yup=True)
