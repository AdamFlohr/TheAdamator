"""The Adamator / ground sequence. World space metres, Z up, frame 0 to 191."""
from mathutils import Matrix as M, Vector as V, Quaternion
from math import sin,cos,radians,sqrt,pi
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def unit(x):
 return V(x).normalized()
def axes(x,y,z):
 return M((x,y,z)).transposed()
def frame(up,front):
 up=unit(up); left=unit(up.cross(V(front)))
 return axes(left,up.cross(left),up)
def rotation(axis,deg):
 return M.Rotation(radians(deg),3,axis)
def align(down,forward):
 return frame(-unit(down),forward)
def point(t,track):
 if t<=track[0][0]:return V(track[0][1:])
 for i in range(len(track)-1):
  a,b=track[i:i+2]
  if t<=b[0]:
   p,q=V(a[1:]),V(b[1:]);before,after=track[max(0,i-1)],track[min(len(track)-1,i+2)]
   dt=b[0]-a[0]; u=(t-a[0])/dt
   u2=u*u;u3=u**3
   m=(q-V(before[1:]))*(.83*dt/(b[0]-before[0]))
   n=(V(after[1:])-p)*(.83*dt/(after[0]-a[0]))
   return p*(2*u3-3*u2+1)+q*(3*u2-2*u3)+m*(u3-2*u2+u)+n*(u3-u2)
 return V(track[-1][1:])
def ease(t,a,b):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def blend(a,b,v):
 return a.to_quaternion().slerp(b.to_quaternion(),v).to_matrix()
def two(a,d,pole,l1,l2):
 axis=unit(d-a);dist=min(l1+l2-.00025,max(abs(l1-l2)+.001,(d-a).length))
 proj=(dist*dist+l1*l1-l2*l2)/(2*dist)
 normal=unit(pole-axis*(axis.dot(pole)))
 return a+proj*axis+sqrt(max(0,l1*l1-proj*proj))*normal,a+axis*dist
class Actor:
 def __init__(self,rig):
  self.rig=rig;self.rest={p.name:p.head_local.copy() for p in rig.data.bones}
  self.old={}
  self.bones=list(rig.pose.bones)
  self.bind={p.name:p.bone.matrix_local.copy() for p in self.bones}
  self.s=self.rest['Thigh.L'].z/.962
 def set(self,k,pt,rot):
  self.D[k]=M.Translation(pt)@rot.to_4x4()@M.Translation(-self.rest[k])
 def body(self,hip,root,chest,head):
  self.D={}
  self.hip=hip
  self.set('Hips',hip+root@(self.rest['Hips']-Z*self.rest['Thigh.L'].z),root)
  self.set('Chest',self.D['Hips']@self.rest['Chest'],chest)
  self.set('Neck',self.D['Chest']@self.rest['Neck'],blend(chest,head,.5))
  self.set('Head',self.D['Neck']@self.rest['Head'],head)
 def leg(self,s,ankle,pole,foot):
  k='.L' if s==1 else '.R'
  a,b,c=['Thigh'+k,'Shin'+k,'Foot'+k]
  start=self.D['Hips']@self.rest[a]
  first=self.rest[b]-self.rest[a];last=self.rest[c]-self.rest[b]
  knee,end=two(start,ankle,pole,first.length,last.length)
  self.set(a,start,align(knee-start,start-end)@align(first,-Y).transposed())
  self.set(b,knee,align(end-knee,end-start)@align(last,-Y).transposed())
  self.set(c,end,foot)
  return knee,end
 def arm(self,s,wrist,pole,reach,palm):
  k='.L' if s==1 else '.R'
  a,b,c=['Arm'+k,'Forearm'+k,'Hand'+k]
  start=self.D['Chest']@self.rest[a]
  first=self.rest[b]-self.rest[a];last=self.rest[c]-self.rest[b]
  elbow,end=two(start,wrist,pole,first.length,last.length)
  self.set(a,start,align(elbow-start,end-start)@align(first,-Y).transposed())
  self.set(b,elbow,align(end-elbow,start-end)@align(last,-Y).transposed())
  hand=align(reach,palm)@align(V((0,-.2,-1)),-s*X).transposed()
  self.set(c,end,hand)
  return elbow,end
 def key(self,t):
  for b in self.bones:
   name=b.name
   if name not in self.D:continue
   A=self.bind[name];parent=self.D[b.parent.name] if b.parent else M.Identity(4)
   m=A.inverted()@parent.inverted()@self.D[name]@A
   q=m.to_quaternion()
   if name in self.old and q.dot(self.old[name])<0:q.negate()
   self.old[name]=q.copy()
   b.rotation_mode='QUATERNION';b.rotation_quaternion=q;b.location=m.translation
   b.keyframe_insert('rotation_quaternion',frame=t,group=name)
   b.keyframe_insert('location',frame=t,group=name)

def act(t,off,bad):
 def path(*a):return point(t,a)
 def e(a,b):return ease(t,a,b)
 def vec(a,b,u):return V(a).lerp(V(b),u)
 # The shoulder stays close to the original floor mark while the belt moves.
 drive=e(24,59);turn=e(29,71);sit=e(74,118);post=e(111,147);rise=e(143,182)
 breath=.008*sin(t*.15)
 hip=path((0,0,0,.17),(20,-.025,-.015,.17),(32,.01,.02,.215),(46,.069,.22,.268),(66,.084,.45,.24),(83,.045,.515,.224),(111,.021,.62,.171),(123,.044,.634,.189),(141,.134,.72,.447),(153,.139,.77,.57),(180,.095,1.008,.855),(191,.11,1.021,.86))
 u=path((0,1,0,-.026),(22,1,.02,-.026),(44,.96,-.29,-.1),(65,.86,-.49,.039),(82,.83,-.49,.18),(112,.61,-.11,.87),(126,.54,-.14,.91),(143,.11,-.6,.78),(156,.03,-.67,.75),(181,-.07,-.18,1),(191,-.05,-.16,1))
 front=path((0,.01,-.08,1),(24,.04,-.15,1),(43,-.15,-.65,.69),(65,-.52,-.85,.34),(82,-.49,-.86,.33),(110,-.57,-.81,.18),(141,-.38,-1,-.14),(177,-.28,-1,-.06))
 chest=frame(u,front)
 root=blend(chest,frame(Z,(-.21,-1,0)),.37*sit+.4*rise)
 look=blend(chest,frame((.68,-.34,.47),(-.49,-.83,.36)),.56*(1-sit))
 look=blend(look,frame((-.12,-.45,.92),(-.34,-1,-.38)),sit)
 off.body(hip,root,chest,look)
 # Opponent's weight shifts off the near hip into a braced kneeling position.
 bh=path((0,.023,-.41,.383),(20,.048,-.397,.363),(40,.034,-.425,.416),(65,-.18,-.55,.386),(89,-.33,-.619,.41),(114,-.474,-.695,.437),(135,-.551,-.702,.398),(153,-.617,-.713,.39),(190,-.658,-.728,.393))
 bu=path((0,.41,.92,.20),(23,.39,.94,.155),(43,.44,.87,.245),(65,.54,.83,.206),(91,.41,.909,.079),(116,.323,.936,.014),(138,.33,.9,-.11),(164,.32,.94,.16),(191,.35,.89,.31))
 bu.z+=breath
 bc=frame(bu,(-.04,.19,-1))
 br=blend(bc,frame((.25,.82,.5),(.3,1,-.6)),.46)
 bad.body(bh,br,bc,blend(bc,frame((.59,.77,.4),(.69,.4,-.9)),.52+.25*e(128,185)))
 for s in (1,-1):
  if s>0:
   ankle=path((0,-.565,-.235,.105),(24,-.535,-.24,.105),(44,-.608,-.23,.138),(67,-.657,-.121,.11),(83,-.588,-.092,.109),(102,-.41,-.078,.239),(115,-.331,-.021,.331),(126,-.321,-.028,.307),(140,.26,.42,.23),(151,.42,1.09,.15),(162,.355,1.214,.100),(191,.355,1.214,.100))
   pole=path((0,-.1,-.25,1),(32,-.1,-.25,1),(61,-.45,-1,1.3),(81,.05,-1,1.24),(107,.86,-.5,.67),(125,.9,-.4,.73),(144,.63,-1,.38),(163,.29,-1,.2),(191,.07,-1,.1))
   ft=blend(frame(Z,(-1,-.32,0)),frame((.52,.78,.23),(-.24,-.38,.935)),e(31,61))
   ft=blend(ft,frame((.76,.31,.24),(-.34,-.52,.91)),e(80,107))
   ft=blend(ft,frame(Z,(-.35,-1,0)),e(126,160))
  else:
   ankle=path((0,-.51,.245,.105),(32,-.51,.245,.105),(61,-.626,.162,.109),(79,-.56,.107,.133),(98,-.531,.161,.10),(118,-.405,.328,.102),(139,-.195,.69,.103),(148,-.195,.69,.103),(191,-.195,.69,.103))
   pole=path((0,-.18,.22,1),(53,-.18,.08,1),(85,-.5,-.4,.94),(117,-.65,-.55,.7),(152,-.23,-.9,.47),(190,-.38,-1,.15))
   ft=blend(frame(Z,(-1,.15,0)),frame(Z,(-.51,-1,0)),e(57,110))
  off.leg(s,ankle,pole,ft)
  # Splayed base with trailing feet.
  knee=bh+V((-.36*s,-.033+.12*s,.102-bh.z))
  a='Thigh.'+('L' if s==1 else 'R')
  hipjoint=bad.D['Hips']@bad.rest[a]
  knee=hipjoint+unit(knee-hipjoint)*(.425)
  knee.z=.098
  toe=unit((.19*s+.15,1,0))
  ankle=knee-toe*.399;ankle.z=.116
  bad.leg(s,ankle,knee-(ankle+hipjoint)*.5,frame((toe.x*.39,toe.y*.39,.93),(-toe.x,-toe.y,-.36)))
 # Bracing wrists and palms.
 for s in (1,-1):
  if s==1:
   bw=path((0,-.099,.102,.042),(33,-.08,.125,.065),(61,-.389,.106,.05),(97,-.624,-.037,.052),(127,-.757,-.09,.046),(149,-.831,-.063,.051),(190,-.82,-.081,.055))
  else:
   bw=path((0,.636,-.239,.046),(24,.668,-.24,.057),(45,.644,-.26,.066),(69,.542,-.302,.053),(94,.401,-.311,.052),(121,.297,-.344,.046),(146,.163,-.406,.043),(190,.106,-.398,.049))
  bad.arm(s,bw,V((-.93*s,-.56,.12)),V((-.38*s,.87,-.102)),-Z)
  if s==1:
   ow=path((0,.105,-.26,.389),(20,.099,-.285,.407),(47,.135,-.216,.381),(73,-.05,-.09,.42),(89,.11,.141,.325),(108,.655,.617,.054),(120,.633,.611,.054),(134,.565,.569,.054),(148,.70,.63,.144),(166,.467,.519,.927),(184,.41,.603,1.264),(191,.43,.622,1.25))
   pole=path((0,-.4,-.65,-.4),(70,-.4,-.76,-.41),(108,1,.14,-.08),(144,1,.3,.1),(177,.35,.11,-1))
   reach=path((0,-1,.11,.53),(75,-1,-.3,.2),(108,1,-.21,-.194),(138,1,-.21,-.15),(173,0,-.76,.63))
   palm=path((0,.14,.85,.32),(76,.15,.23,.39),(108,0,0,-1),(143,0,0,-1),(172,-1,-.3,.1))
  else:
   ow=path((0,.412,.246,.539),(21,.406,.224,.542),(42,.35,.223,.605),(68,.177,.071,.648),(91,-.015,.093,.632),(117,-.233,.041,.546),(135,-.277,-.023,.522),(148,-.323,-.007,.588),(165,-.304,.193,1.016),(186,-.153,.405,1.303),(191,-.158,.416,1.285))
   pole=path((0,.1,.87,-.38),(55,-.25,.48,-.8),(88,-.78,.1,-.16),(127,-.89,.19,.02),(162,-.59,.04,-1))
   reach=path((0,-.72,-.43,.55),(55,-.85,-.64,.23),(87,-.68,-.66,-.33),(122,-.41,-1,-.25),(145,-.32,-1,-.13),(179,-.22,-.8,.36))
   palm=path((0,.36,-.83,-.4),(71,.3,-.4,-1),(139,.12,.14,-1),(178,1,-.25,-.34))
  off.arm(s,ow,pole,reach,palm)
  if s==1 and 76<t<108:
   # Interpolate the hand orientation as a unit while the palm turns to the ground.
   start=align(V((-1,-.3,.2)),V((.15,.23,.39)))@align(V((0,-.2,-1)),-X).transposed()
   stop=align(V((1,-.21,-.194)),-Z)@align(V((0,-.2,-1)),-X).transposed()
   anchor=off.D['Hand.L']@off.rest['Hand.L']
   off.set('Hand.L',anchor,blend(start,stop,e(76,108)))

 off.key(t);bad.key(t)
