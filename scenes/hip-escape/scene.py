import os,sys,bpy as b
from pathlib import Path
from math import radians,pi,sin,cos
from mathutils import Vector as V
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(here))
from pose import Actor,act,point
def argv(key,default):
 return sys.argv[sys.argv.index(key)+1] if key in sys.argv else default
frames=[int(i) for i in argv('--checks','10,64,112,185').split(',')]
width=int(argv('--size','768'))
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.fps=24;s.render.fps_base=1.001;s.frame_start=0;s.frame_end=191
s.render.engine='CYCLES';s.cycles.samples=int(argv('--samples','3'));s.cycles.use_denoising=False
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
s.render.resolution_x=width;s.render.resolution_y=width*9//16;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.use_persistent_data=True
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Night');s.world.color=(.077,.102,.151)
def cast(name,id):
 old=set(s.objects);b.ops.import_scene.gltf(filepath=str(root/'assets'/(name+'-base.glb')))
 new=set(s.objects)-old
 rig=next(o for o in new if o.type=='ARMATURE')
 rig.name=id
 for ob in new:
  if ob.type=='MESH':ob.name=id+' | Costume'
 return Actor(rig)
off=cast('officer','SMS 001 | Mark')
bad=cast('suspect','SMS 002 | Suspect')
def mat(name,c,r=.63,metal=0):
 m=b.data.materials.new(name);m.use_nodes=True
 shader=m.node_tree.nodes.get('Principled BSDF')
 shader.inputs['Base Color'].default_value=(*c,1);shader.inputs['Roughness'].default_value=r
 shader.inputs['Metallic'].default_value=metal
 return m
def box(name,xyz,whd,m,bevel=0):
 x,y,z=[v*.5 for v in whd]
 mesh=b.data.meshes.new(name);mesh.from_pydata([(a*x,d*y,c*z) for c in (-1,1) for a,d in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 ob=b.data.objects.new(name,mesh);s.collection.objects.link(ob);ob.location=xyz
 ob.data.materials.append(m)
 if bevel:
  mod=ob.modifiers.new('Edge','BEVEL');mod.width=bevel;mod.segments=3
 return ob
def aim(o,p):
 o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,at,color,power,size,h=None):
 data=b.data.lights.new(name,'AREA');data.energy=power;data.color=color
 data.shape='RECTANGLE';data.size=size;data.size_y=h or size
 ob=b.data.objects.new(name,data);s.collection.objects.link(ob);ob.location=loc;aim(ob,at)
 return ob
floor=mat('Asphalt',(.092,.112,.14),.46)
box('Floor',(0,0,-.094),(30,30,.18),floor)
light('Warm key',(-2,-2.8,4.9),(0,0,.25),(1,.69,.44),510,3.3)
light('Edge',(.55,3.6,2.33),(0,0,.25),(.25,.61,1),615,3,.43)
light('Bounce',(2.55,-.11,3.8),(0,0,.45),(.68,.85,1.),188,2.4)
cam=b.data.objects.new('Escape | A',b.data.cameras.new('Dolly'));s.collection.objects.link(cam);s.camera=cam
def shot(t):
 if t<86: eye=(1.55,-2.13,3.44);target=(0,-.27,.22);lens=47
 elif t<144: eye=(2.74,-1.52,2.08);target=(0,.032,.35);lens=41
 else: eye=(3.56,-1.43,1.75);target=(-.18,.12,.72);lens=37
 return eye,target,lens
def camera(t):
 eye,target,lens=shot(t)
 cam.location=eye;aim(cam,target);cam.data.lens=lens
 cam.data.dof.focus_distance=(V(eye)-V(target)).length
 for p in ('location','rotation_euler'):cam.keyframe_insert(p,frame=t)
 cam.data.keyframe_insert('lens',frame=t);cam.data.dof.keyframe_insert('focus_distance',frame=t)
if (here/'garage.py').is_file():exec((here/'garage.py').read_text())
for t in (range(192) if '--build' in sys.argv else frames):
 act(t,off,bad);camera(t)
if '--build' in sys.argv:
 # Smooth quick changes in the elbow pole, leaving held floor contacts untouched.
 from mathutils import Quaternion
 for tag,lo,hi in [('Arm.L',86,106),('Forearm.L',86,106),('Hand.L',86,106),('Arm.L',146,164),('Forearm.L',146,164),('Forearm.R',146,166),('Hand.L',146,164)]:
  import math
  curves=[c for c in off.rig.animation_data.action.fcurves if c.data_path=='pose.bones["'+tag+'"].rotation_quaternion']
  raw=[Quaternion([c.evaluate(i) for c in curves]) for i in range(192)]
  for i in range(lo+1,hi):
   smooth=Quaternion(tuple(sum(raw[i+j][k]*math.exp(-.5*(j/2.65)**2) for j in range(-7,8)) for k in range(4))).normalized()
   q=raw[i].slerp(smooth,min(1.,min(i-lo,hi-i)/5))
   for k,c in enumerate(curves):c.keyframe_points[i].co.y=q[k]
 for a in b.data.actions:
  for fc in a.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 for tag,num in [('01  Cross-body pressure',0),('02  Hip movement',39),('03  Separation',89),('04  Recovery',137)]:s.timeline_markers.new(tag,frame=num)
 s.frame_set(0)
 s.render.resolution_x=3840;s.render.resolution_y=2160
 s.cycles.samples=72
 s.render.image_settings.color_depth='16'
 s.render.filepath='//frames/escape-'
 s.render.use_overwrite=False
 for screen in b.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    area.spaces.active.region_3d.view_perspective='CAMERA'
    area.spaces.active.overlay.show_overlays=False
 b.ops.file.pack_all()
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath(argv('--out','Hip-Escape.blend')),compress=True)
 s.cycles.samples=int(argv('--samples','3'));s.render.resolution_x=width;s.render.resolution_y=width*9//16
 s.render.use_overwrite=True
if '--skip' not in sys.argv:
 for t in frames:
  s.frame_set(t);s.render.filepath=os.path.abspath(argv('--prefix','key')+'-%03d.png'%t)
  b.ops.render.render(write_still=True)
