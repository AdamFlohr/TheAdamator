# Garage location, camera blocking and lens treatment.
from pose import ease
s.world.color=(.013,.025,.054)
s.view_settings.exposure=.18
s.cycles.sample_clamp_indirect=3.0
s.cycles.sample_clamp_direct=8.0
s.cycles.use_adaptive_sampling=False
for k,power in [('Warm key',378),('Edge',320),('Bounce',116)]:
 b.data.objects[k].data.energy=power
b.data.objects['Warm key'].location=(-2.8,-2.7,3.05)
b.data.objects['Warm key'].data.size=1.7
b.data.objects['Warm key'].data.color=(1,.59,.36)
b.data.objects['Edge'].location=(.23,4.0,2.23)
b.data.objects['Edge'].data.color=(.24,.67,1.)
light('Return light',(-2.58,.41,1.86),(.06,0,.3),(1,.44,.20),109,.54,1.9)
light('Door spill',(2.8,-3.8,1.45),(.35,-.32,.26),(.33,.66,1.),114,1.35,2.2)
def lit(name,c,power):
 m=mat(name,c)
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Emission Color'].default_value=(*c,1)
 p.inputs['Emission Strength'].default_value=power
 return m
def rough(m,c,d,scale=5.4):
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 def node(ty):return nt.nodes.new('ShaderNode'+ty)
 def connect(a,key,j,slot):nt.links.new(a.outputs[key],j.inputs[slot])
 tex=node('TexCoord')
 def noise(res):
  n=node('TexNoise');n.inputs['Scale'].default_value=res;n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.72
  connect(tex,'Object',n,'Vector')
  return n
 n=noise(scale)
 ramp=node('ValToRGB');r=ramp.color_ramp
 r.elements[0].position=.22;r.elements[0].color=(*c,1)
 r.elements[1].position=.81;r.elements[1].color=(*d,1)
 connect(n,'Fac',ramp,'Fac');connect(ramp,'Color',bs,'Base Color')
 rp=node('MapRange');rp.inputs['To Min'].default_value=.25;rp.inputs['To Max'].default_value=.67
 connect(n,'Fac',rp,'Value');connect(rp,'Result',bs,'Roughness')
 bump=node('Bump');bump.inputs['Strength'].default_value=.31;bump.inputs['Distance'].default_value=.011
 connect(noise(161),'Fac',bump,'Height');connect(bump,'Normal',bs,'Normal')
rough(floor,(.012,.016,.02),(.065,.079,.098),1.4)
concrete=mat('Cast concrete',(.066,.086,.102));rough(concrete,(.025,.037,.057),(.21,.226,.224),1.12)
paint=mat('Worn amber',(.47,.217,.041));rough(paint,(.042,.036,.03),(.74,.432,.088),10.)
stripe=mat('Line paint',(.4,.45,.48));rough(stripe,(.076,.08,.075),(.451,.434,.374),19.)
steel=mat('Cold steel',(.041,.057,.075),.33,.58)
void=mat('Expansion joint',(.009,.013,.016))
aqua=lit('Fluorescent tube',(.34,.83,1.),5.5)
amber=lit('Tungsten', (1.,.34,.081),7.1)
red=lit('Brake lights',(1,.017,.004),5.8)
for i in range(-4,5):
 y=1.72+3.21*i
 box('Bay marker',(-2,y,-.0036),(9.2,.084,.00071),stripe)
 box('Faded edge',(-1.81+.02*i,y-1.61,-.00375),(.088,3.13,.0006),paint)
 box('End stop',(-4.92,y-1.61,.073),(.24,1.84,.15),concrete,.034)
 box('Expansion',(-.86+i*3.6,0,-.00385),(.007,24,.00023),void)
for x in [-7.8,-3.65,3.87,8.]:
 for y in [-7.5,-3.27,3.24,7.52]:
  box('Pillar',(x,y,1.77),(.69,.72,3.55),concrete,.028)
  box('Black base',(x,y,.34),(.706,.736,.69),void,.018)
  box('Amber surround',(x,y,.87),(.71,.74,.37),paint,.018)
  box('Trim',(x,y,1.125),(.709,.739,.049),paint,.014)
  box('Vertical fixture',(x+.36,y,1.72),(.04,.12,.79),steel)
  box('Worklight',(x+.383,y,1.72),(.015,.055,.64),amber)
box('Deck lid',(0,0,3.53),(25,25,.25),concrete)
for y in [-8,-5,-2.43,2.43,5,8]:
 box('Overhead',(-1,y,3.265),(23,.32,.35),concrete)
 for x in (-6,-2,2,6):
  box('Fixture',(x,y,3.021),(2.07,.21,.113),steel)
  box('Tube',(x,y,2.951),(1.83,.14,.035),aqua)
for i in range(-7,8):
 y=i*1.23
 box('Distant wall',(-9.36,y,1.45),(.21,1.215,3.98),steel)
 box('Slot',(-9.22,y,1.63),(.08,.024,2.8),aqua if i%3 else amber)
 box('Distant rail',(-9.04,y,.81),(.12,1.24,.15),concrete)
for i in range(-6,7):
 x=i*1.59
 box('Shutter',(x,8.48,1.51),(1.56,.15,3.37),steel)
 box('Marker',(x,8.334,1.89),(.93,.04,.052),aqua)
 box('Recess',(x,8.34,.4),(.35,.13,.13),amber)
# Parked, unmarked cars set back from the action.
for x,y in [(-5.22,.075),(-4.91,6.1),(-5.26,-5.06)]:
 box('Parked car',(x,y,.57),(3.84,1.79,.77),steel,.19)
 box('Cabin',(x-.27,y,1.01),(2.39,1.65,.76),void,.31)
 box('Bumper',(x+1.91,y,.387),(.11,1.665,.13),steel,.04)
 for side in (-1,1):
  box('Tail lamp',(x+1.925,y+side*.622,.777),(.045,.354,.075),red,.018)
  box('Running lamp',(x+1.921,y+side*.617,.674),(.028,.326,.026),red,.01)
  box('Tire',(x+1.22,y+.73*side,.226),(.625,.271,.45),void,.105)
light('Pool',(-4.5,1.15,2.3),(-3.45,2.05,0),(.16,.47,.91),145,1.71)
light('Rear spill',(-3.21,.035,.745),(-2.627,.2,.005),(1,.025,.006),12,.56)
light('Background',(-6.1,5.61,2.7),(-7.42,4.37,0),(1,.49,.22),255,2.6)
light('Softbox',(1.77,-1.15,2.51),(.4,0,.43),(1.,.84,.67),69,1.2)
cam.data.dof.use_dof=True
cam.data.dof.aperture_fstop=2.44
cam.data.dof.aperture_blades=8
def shot(t):
 # Camera cuts keep the officer screen-right.
 if t<39:
  a=ease(t,-10,49); eye=(1.35+.41*a,-2.86+.54*a,2.06+.26*a);target=(.112,-.39,.265);lens=38+1.9*a
 elif t<89:
  a=ease(t,30,96);eye=(.23-.31*a,-.56+.255*a,3.17-.09*a);target=(.02,-.21+.13*a,.216);lens=34+1*a
 elif t<137:
  a=ease(t,82,147);eye=(2.24+.26*a,-1.77+.37*a,1.55+.16*a);target=(.041,-.062,.307+.068*a);lens=39+1*a
 else:
  a=ease(t,134,192); eye=(3.63+1.15*a,-1.89+.17*a,1.21-.44*a);target=(-.035,.115,.428+.449*a);lens=39+1*a
 return eye,target,lens
s.use_nodes=True;nt=s.node_tree;nt.nodes.clear()
source=nt.nodes.new('CompositorNodeRLayers')
glow=nt.nodes.new('CompositorNodeGlare');glow.glare_type='FOG_GLOW';glow.threshold=1.45;glow.size=7;glow.quality='HIGH';glow.mix=-.63
output=nt.nodes.new('CompositorNodeComposite')
nt.links.new(source.outputs['Image'],glow.inputs['Image']);nt.links.new(glow.outputs[0],output.inputs[0])
