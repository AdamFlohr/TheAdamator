import bpy as b
from math import degrees
s=b.context.scene
print('CHECK', s.frame_start,s.frame_end,s.render.resolution_x,s.render.resolution_y,s.render.fps,s.render.fps_base)
imgs=[i for i in b.data.images if i.source=='FILE']
print('IMAGES',[(i.name, i.packed_file is not None) for i in imgs])
assert all(i.packed_file for i in imgs)
assert len(imgs)>=4
rigs=[o for o in s.objects if o.type=='ARMATURE']
print('RIGS',[(r.name,len(r.pose.bones)) for r in rigs]);assert len(rigs)==2
print('CUTS',[(m.name,m.frame) for m in s.timeline_markers])
for r in rigs:
 a=r.animation_data.action
 for bone in r.pose.bones:
  curves=[c for c in a.fcurves if c.data_path=='pose.bones["'+bone.name+'"].rotation_quaternion']
  if not curves:continue
  assert all(len(c.keyframe_points)==192 for c in curves)
  from mathutils import Quaternion as Q
  angles=[];pr=None
  for t in range(192):
   q=Q([c.evaluate(t) for c in curves])
   if pr:angles.append((degrees(q.rotation_difference(pr).angle),t))
   pr=q
  if max(angles)[0]>16: print('JOINT',r.name,bone.name,max(angles))
print('VALID')
