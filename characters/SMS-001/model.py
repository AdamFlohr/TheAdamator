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
 bone('Arm.'+k,'Chest',(.218*s,0,1.456),(.318*s,.007,1.148))
 bone('Forearm.'+k,'Arm.'+k,(.318*s,.007,1.148),(.353*s,-.094,.892))
 bone('Hand.'+k,'Forearm.'+k,(.353*s,-.094,.892),(.355*s,-.126,.746))
 bone('Thigh.'+k,'Hips',(.107*s,0,.962),(.13*s,0,.524))
 bone('Shin.'+k,'Thigh.'+k,(.13*s,0,.524),(.15*s,.013,.102))
 bone('Foot.'+k,'Shin.'+k,(.15*s,.013,.102),(.15*s,-.17,.056))
 bone('Thumb.'+k,'Hand.'+k,(.337*s,-.138,.865),(.326*s,-.157,.812))
 for j in range(4):
  bone('Finger%d.'%j+k,'Hand.'+k,(.355*s,-.145+.018*j,.812),(.35*s,-.158+.018*j,.746))
arm=b.data.armatures.new('Field Rig');rig=b.data.objects.new('Field Officer',arm)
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
for n,c in [('skin','cb9976'),('shade','986348'),('hem','293441'),('ink','121b25'),('blue','192b42'),('boot','171b21'),('welt','414755'),('pants','998571'),('pocket','857262'),('badge','9b6733'),('text','dad5bf'),('glove','27282c')]:material(n,c)
material('Gold','deaa5f',None,.31,.7);material('silver','a0afb5',None,.35,.69)
material('canvas','ffffff','twill.png');material('patch','ffffff','plate.png')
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
 bridge=.017*bell(1.686,.012)+.014*bell(1.707,.03)
 y+=f*(.005*bell(1.718,.011)*exp(-((abs(x)-.038)/.025)**2)-bridge*exp(-(x/.016)**2)-.005*bell(1.697,.012)*exp(-((abs(x)-.048)/.021)**2)-.003*bell(1.661,.009)*exp(-(x/.033)**2))
 return (x*1.086,y*1.04,1.702+(z-1.702)*1.022)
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
shell([(1.489,0,0,.138,.11,C),(1.547,0,0,.092,.083,{C:.35,N:.65}),(1.598,0,.005,.078,.077,{N:.7,H:.3}),(1.631,0,.005,.069,.074,{H:.8,N:.2}),(1.67,0,0,.063,.067,H)],'skin',C,36)
shell([(.852,0,0,.112,.091,P),(.908,0,0,.168,.128,P),(.95,0,0,.195,.141,P),(1.019,0,0,.191,.139,P)],'pants',P,44)
shell([(1.01,0,0,.187,.125,P),(1.04,0,0,.19,.139,P),(1.11,0,0,.178,.138,{C:.5,P:.5}),(1.27,0,0,.192,.146),(1.39,0,-.012,.233,.149),(1.473,0,-.002,.252,.134),(1.514,0,0,.204,.106),(1.56,0,0,.105,.091)],'blue',C,44)
shell([(1.072,0,0,.187,.149),(1.097,0,0,.199,.157),(1.269,0,0,.202,.167),(1.398,0,-.008,.229,.171),(1.44,0,-.004,.227,.163),(1.488,0,0,.188,.14)],'canvas',C,40,.76)
shell([(1.487,0,0,.134,.117),(1.534,0,0,.12,.108),(1.565,0,0,.107,.093)],'ink',C,30)
shell([(1.53,0,0,.126,.114),(1.58,0,.009,.114,.102),(1.583,0,.009,.11,.099)],'hem',C,36)
block((0,-.167,1.307),(.34,.054,.301),'ink',C,bv=.012)
block((0,-.197,1.394),(.326,.013,.097),'hem',C)
a=[vert((x,-.205,z),(u,v),C) for x,z,u,v in [(-.158,1.35,0,0),(.158,1.35,1,0),(.158,1.438,1,1),(-.158,1.438,0,1)]]
poly(tuple(a),'patch')
for i in range(4):
 for j in range(-3,4):block((j*.045,-.198,1.197+.038*i),(.043,.012,.023),'hem',C)
for s in (-1,1):
 block((s*.145,-.055,1.484),(.089,.215,.067),'ink',C,bv=.012)
 block((s*.145,-.141,1.48),(.078,.061,.078),'canvas',C)
 block((s*.145,-.171,1.488),(.07,.014,.021),'welt',C)
 block((s*.134,-.179,1.183),(.083,.077,.154),'canvas',C,bv=.012)
 block((s*.134,-.221,1.215),(.086,.012,.067),'ink',C)
 ell((s*.134,-.23,1.203),(.006,.003,.006),'silver',C)
block((.134,-.18,1.486),(.074,.047,.084),'boot',C)
for j in range(6):block((.134,-.205,1.47+j*.007),(.052,.004,.003),'welt',C)
for j in range(40):
 def lead(i):
  q=i/40;return (.156+.061*q+.004*cos(i*2.7),-.176+.29*q,1.513+.081*sin(q*3.7)-.081*q+.004*sin(i*2.7))
 line(lead(j),lead(j+1),.006,'ink',C)
ell((-.128,-.175,1.492),(.038,.012,.043),'Gold',C,12)
ell((-.128,-.187,1.492),(.026,.006,.031),'badge',C,10)
ell((-.128,-.193,1.492),(.017,.004,.018),'blue',C,16)
for j in range(6):
 a=j*pi/3;line((-.128,-.198,1.492),(-.128+.012*cos(a),-.198,1.492+.012*sin(a)),.0016,'Gold',C)
shell([(.986,0,0,.203,.159),(1.066,0,0,.202,.161)],'ink',P,40)
block((0,-.167,1.025),(.096,.017,.055),'welt',P)
def fold(x,y,z,a):
 p=(1-cos((z-1.221)*19))*.5
 m=.003*p*(sin(9*a+z*28)+.63*sin(15*a-z*72))
 return x+m*sin(a),y-m*cos(a),z+.009*p*sin(a*2+z*9)
for s,k in [(1,'L'),(-1,'R')]:
 A='Arm.'+k;E='Forearm.'+k;D='Hand.'+k;B='Thigh.'+k;J='Shin.'+k;L='Foot.'+k
 for j in range(4):
  a=s*(.62+.49*j);block((.198*sin(a),-.16*cos(a),1.024),(.071,.071,.12),'ink',P,a)
  block((.23*sin(a),-.192*cos(a),1.048),(.073,.029,.054),'hem',P,a)
 shell([(1.221,.305*s,0,.089,.093),(1.264,.296*s,0,.091,.091),(1.301,.29*s,0,.093,.092),(1.331,.281*s,0,.104,.105),(1.357,.275*s,0,.098,.101),(1.41,.26*s,0,.112,.108),(1.465,.237*s,0,.12,.106),(1.5,.227*s,0,.104,.096),(1.53,.217*s,0,.079,.064),(1.545,.211*s,0,.025,.035)],'blue',A,54,1.,fold)
 shell([(1.213,.306*s,0,.092,.096),(1.242,.305*s,0,.093,.095)],'hem',A,28)
 ell((s*.372,0,1.371),(.013,.064,.079),'ink',A,16)
 ell((s*.382,0,1.373),(.008,.054,.065),'Gold',A,10)
 ell((s*.386,0,1.373),(.007,.047,.058),'blue',A,10)
 ell((s*.392,0,1.374),(.005,.021,.029),'Gold',A,8)
 shell([(.875,.353*s,-.094,.035,.034),(.939,.35*s,-.076,.044,.043),(1.02,.339*s,-.041,.059,.06),(1.093,.323*s,-.012,.063,.064),(1.152,.317*s,.003,.058,.058,{E:.52,A:.48}),(1.209,.309*s,0,.071,.073,A),(1.27,.291*s,0,.074,.073,A)],'skin',E,28)
 line((.353*s,-.094,.876),(.351*s,-.078,.928),.048,'ink',E,24)
 if s==1:
  ell((.397,-.087,.912),(.012,.029,.03),'silver',E,20)
  ell((.407,-.087,.912),(.005,.023,.023),'boot',E,20)
 ell((.351*s,-.114,.845),(.035,.053,.066),'glove',D,20)
 ell((.333*s,-.151,.83),(.018,.023,.045),'ink','Thumb.'+k)
 for j in range(4):
  ell((.354*s,-.152+.023*j,.788+.004*j),(.014,.013,.049-.003*j),'glove','Finger%d.'%j+k)
 shell([(.081,.15*s,.013,.062,.068),(.136,.15*s,0,.079,.081),(.171,.15*s,0,.079,.079),(.197,.15*s,0,.074,.078),(.232,.15*s,.01,.082,.079),(.27,.15*s,0,.075,.08),(.399,.148*s,.01,.084,.093),(.489,.13*s,0,.078,.093),(.522,.13*s,0,.087,.096,{B:.5,J:.5}),(.575,.13*s,0,.099,.099,B),(.713,.12*s,0,.107,.125,B),(.908,.104*s,0,.118,.132,B),(.99,.093*s,0,.102,.132,P)],'pants',J,28)
 block((.218*s,.013,.718),(.052,.171,.168),'pocket',B,bv=.014)
 block((.248*s,.013,.768),(.014,.18,.061),'pants',B)
 shell([(.003,.15*s,-.051,.069,.146),(.034,.15*s,-.051,.07,.146),(.074,.15*s,-.044,.067,.137),(.1,.15*s,.008,.064,.074),(.164,.15*s,.013,.068,.071)],'boot',L,24,.72)
 block((.15*s,-.05,.012),(.143,.29,.025),'ink',L)
V=[(x*(1-.092*min(1,max(0,(abs(x)-.155)/.13))) if z>1.20 else x*(1-.092*min(1,max(0,(abs(x)-.16)/.13))*min(1,max(0,(z-.8)/.40))),y,z) for x,y,z in V]
mesh=b.data.meshes.new('Tailored uniform');mesh.from_pydata(V,[],F);mesh.update()
ob=b.data.objects.new('Officer',mesh);scene.collection.objects.link(ob)
for m in mats.values():mesh.materials.append(m)
uv=mesh.uv_layers.new()
for poly,mi in zip(mesh.polygons,M):
 poly.material_index=mi;poly.use_smooth=True
 for i in poly.loop_indices:uv.data[i].uv=UV[mesh.loops[i].vertex_index]
groups={k:ob.vertex_groups.new(name=k) for k in bones}
for j,g in enumerate(G):
 for k,w in g.items():groups[k].add([j],w,'REPLACE')
ob.parent=rig;ob.modifiers.new('Skin','ARMATURE').object=rig
for t,yaw,tilt,bend in [(0,-.48,.14,0),(19,-.40,.18,.012),(43,.38,-.07,-.061),(59,.48,.01,-.039),(71,.45,.035,-.035)]:
 for name,r in [('Head',(tilt,yaw,0)),('Chest',(.023*sin(t*.04),bend,.015)),('Arm.L',(0,0,-.041*sin(t*.05))),('Forearm.R',(.11*sin(t*.052),0,0))]:
  q=rig.pose.bones[name];q.rotation_mode='XYZ';q.rotation_euler=r;q.keyframe_insert('rotation_euler',frame=t)
rig.animation_data.action.name='Lookout'
scene.frame_start=0;scene.frame_end=71;scene.frame_set(0)
b.ops.export_scene.gltf(filepath=os.path.abspath('Mark-Officer-V02.glb'),export_format='GLB',export_animations=True,export_frame_range=True,export_force_sampling=True,export_yup=True)
rig.animation_data_clear()
for q in rig.pose.bones:q.matrix_basis=Matrix.Identity(4)
b.context.view_layer.update()
b.ops.export_scene.gltf(filepath=os.path.abspath('officer-base.glb'),export_format='GLB',export_animations=False,export_yup=True)
