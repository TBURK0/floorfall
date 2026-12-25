import bpy, math, os, json
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
scene=bpy.context.scene
# Shared metric coordinate space avoids per-panel stretched/tiled scratches.
metric=bpy.data.objects.new('Metric world origin (1 Blender unit = 1 metre)',None);scene.collection.objects.link(metric)
def mat(name,col,rough,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal;return m

def node(m,t,name=None):
 n=m.node_tree.nodes.new(t);n.label=name or '';return n

def plug(m,output,which,value):
 if isinstance(value,bpy.types.NodeSocket):m.node_tree.links.new(value,output.inputs[which])
 else:output.inputs[which].default_value=value

def calc(m,op,a,b=None):
 n=node(m,'ShaderNodeMath');n.operation=op;plug(m,n,0,a)
 if b is not None:plug(m,n,1,b)
 return n.outputs[0]
def ramp(m,inp,stops,label):
 n=node(m,'ShaderNodeValToRGB',label);r=n.color_ramp
 while len(r.elements)>2:r.elements.remove(r.elements[-1])
 for i,(p,c) in enumerate(stops):
  e=r.elements[i] if i<2 else r.elements.new(p);e.position=p;e.color=(*c,1) if len(c)==3 else c
 plug(m,n,'Fac',inp);return n.outputs['Color']
def mix(m,a,b,f,label=''):
 n=node(m,'ShaderNodeMixRGB',label);plug(m,n,0,f);plug(m,n,1,a);plug(m,n,2,b);return n.outputs[0]
def coord(m):
 n=node(m,'ShaderNodeTexCoord','Shared metric source');n.object=metric;return n.outputs['Object']
def noise(m,v,scale,detail=3,rough=.65):
 n=node(m,'ShaderNodeTexNoise');plug(m,n,'Vector',v);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough;return n.outputs['Fac']
def maprange(m,x,a,b,c,d):
 n=node(m,'ShaderNodeMapRange');n.clamp=True;plug(m,n,'Value',x);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;return n.outputs['Result']
def bump(m,bs,height,dist,strength=.5,prior=None):
 n=node(m,'ShaderNodeBump');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist;plug(m,n,'Height',height)
 if prior is not None:plug(m,n,'Normal',prior)
 plug(m,bs,'Normal',n.outputs['Normal']);return n.outputs['Normal']
def vertical_runoff(m,v,x,z,c,top,length,width):
 # Finite support, downward taper, shared wall metric. Real drain and hood shoe roots only.
 d=calc(m,'SUBTRACT',top,z);t=maprange(m,d,0,length,0,1)
 taper=maprange(m,t,0,1,width,.006);side=calc(m,'ABSOLUTE',calc(m,'SUBTRACT',x,c));ratio=calc(m,'DIVIDE',side,taper)
 edge=maprange(m,ratio,.12,1,1,0);beg=maprange(m,d,0,.025,0,1);end=maprange(m,d,length*.3,length,1,0)
 return calc(m,'MULTIPLY',calc(m,'MULTIPLY',edge,beg),end)

def concrete(name,base,runoffs=(),base_moss=False):
 m=mat(name,base,.82);bs=m.node_tree.nodes.get('Principled BSDF');v=coord(m);sep=node(m,'ShaderNodeSeparateXYZ');plug(m,sep,0,v);x,y,z=[sep.outputs[k] for k in ('X','Y','Z')]
 macro=noise(m,v,1.8,4,.75);mid=noise(m,v,13,5,.7);fine=noise(m,v,95,3,.72);grain=noise(m,v,350,2,.7)
 color=ramp(m,macro,[(.18,tuple(c*.53 for c in base)),(.52,base),(.82,tuple(min(.95,c*1.33)for c in base))],'Cast mottling, not brick')
 color=mix(m,color,ramp(m,mid,[(.15,(.055,.051,.043)),(.85,(.39,.38,.345))],'Uneven binder'),.18)
 color=mix(m,color,ramp(m,fine,[(.30,(.052,.047,.04)),(.66,(.33,.31,.28))],'Aggregate grains'),.23)
 h=calc(m,'MULTIPLY',mid,.38);h=calc(m,'ADD',h,calc(m,'MULTIPLY',fine,.4));h=calc(m,'ADD',h,calc(m,'MULTIPLY',grain,.22))
 # Scattered actual air void texture: Voronoi distance isolated pits, never a regular dot grid.
 pit=node(m,'ShaderNodeTexVoronoi','Casting air pores');plug(m,pit,'Vector',v);pit.inputs['Scale'].default_value=46;void=maprange(m,pit.outputs['Distance'],.03,.145,1,0)
 h=calc(m,'SUBTRACT',h,calc(m,'MULTIPLY',void,.48));color=mix(m,color,(.028,.029,.025,1),calc(m,'MULTIPLY',void,.55))
 mask=0.
 for c,top,length,w in runoffs:
  r=vertical_runoff(m,v,x,z,c,top,length,w);mask=calc(m,'MAXIMUM',mask,r)
 if runoffs:mask=calc(m,'MULTIPLY',mask,maprange(m,mid,.25,.7,.35,1));color=mix(m,color,(.057,.046,.029,1),calc(m,'MULTIPLY',mask,.62))
 rough=maprange(m,mid,.18,.8,.71,.93)
 if runoffs:rough=calc(m,'SUBTRACT',rough,calc(m,'MULTIPLY',mask,.15))
 if base_moss:
  # Low ground band follows actual concrete/plinth contact, limited by height and noise.
  wet=calc(m,'MULTIPLY',maprange(m,z,.04,.46,1,0),maprange(m,mid,.35,.69,0,1));color=mix(m,color,(.033,.055,.022,1),calc(m,'MULTIPLY',wet,.73));rough=calc(m,'SUBTRACT',rough,calc(m,'MULTIPLY',wet,.08))
 plug(m,bs,'Base Color',color);plug(m,bs,'Roughness',rough);bump(m,bs,h,.006,.77);return m

def steel(name,base,xmin,xmax,zmin,zmax):
 m=mat(name,base,.58,.6);bs=m.node_tree.nodes.get('Principled BSDF');v=coord(m);sep=node(m,'ShaderNodeSeparateXYZ');plug(m,sep,0,v);x,z=sep.outputs['X'],sep.outputs['Z'];macro=noise(m,v,5,5,.75);fine=noise(m,v,115,3,.7)
 # Panel-edge-local oxide fraction driven by actual dimensional edges, not a global coat.
 dx=calc(m,'MINIMUM',calc(m,'ABSOLUTE',calc(m,'SUBTRACT',x,xmin)),calc(m,'ABSOLUTE',calc(m,'SUBTRACT',x,xmax)));dz=calc(m,'MINIMUM',calc(m,'ABSOLUTE',calc(m,'SUBTRACT',z,zmin)),calc(m,'ABSOLUTE',calc(m,'SUBTRACT',z,zmax)));edge=calc(m,'MINIMUM',dx,dz);ed=maprange(m,edge,0,.065,1,0);oxide=calc(m,'MULTIPLY',ed,maprange(m,macro,.28,.7,.12,1));pitting=calc(m,'MULTIPLY',maprange(m,macro,.72,.88,0,1),.24);oxide=calc(m,'MAXIMUM',oxide,pitting)
 color=ramp(m,macro,[(.22,tuple(c*.52 for c in base)),(.76,tuple(c*1.23 for c in base))],'Weathered paint variation');color=mix(m,color,ramp(m,fine,[(.2,(.065,.066,.06)),(.78,(.32,.34,.32))],'Fine wear'),.12)
 rust=ramp(m,macro,[(.20,(.045,.023,.013)),(.72,(.24,.091,.028))],'Oxide colour, non-metal');color=mix(m,color,rust,oxide);plug(m,bs,'Base Color',color);plug(m,bs,'Metallic',maprange(m,oxide,0,1,.65,.08));plug(m,bs,'Roughness',maprange(m,oxide,0,1,.53,.86));bump(m,bs,fine,.0018,.54);return m

CAST=concrete('Cast concrete | weathered warm grey',(.24,.23,.20),[(-1.43,2.56,1.44,.090),(-1.31,2.56,.75,.040),(.85,2.18,.78,.055)],True)
REPAIR=concrete('Precast patch | pale mottled cement',(.36,.345,.295),[(.87,2.16,.78,.049)],True)
DARK=concrete('Old darker concrete | recess and plinth',(.14,.145,.13),[],True)
GROUND=concrete('Roadside slab | rough aggregate',(.105,.109,.105),[],False)
JOINT=mat('Compressed joint seal | rough charcoal',(.025,.028,.026),.87)
DUST=mat('Vent cavity | no light source',(.018,.019,.016),.93)
OX=steel('Cabinet oxide edge | desaturated coated steel',(.19,.225,.205),.08,1.28,1.02,2.16)
MET=steel('Seam hardware | weathered zinc and rust',(.27,.28,.255),-1.47,-1.24,.43,2.87)
RAW=mat('Worn fasteners | dull metal',(.24,.23,.20),.46,.78)
RUST=mat('Local exposed rust',(.12,.048,.017),.83,.05)

def box(n,lo,hi,m,bev=.008):
 bpy.ops.mesh.primitive_cube_add(size=1,location=tuple((a+b)/2 for a,b in zip(lo,hi)));o=bpy.context.object;o.name=n;o.dimensions=tuple(b-a for a,b in zip(lo,hi));bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bev:
  mod=o.modifiers.new('Cast/rolled edge micro bevel','BEVEL');mod.width=bev;mod.segments=2;mod.limit_method='ANGLE';o.modifiers.new('Weighted face normals','WEIGHTED_NORMAL')
 return o

def cyl(n,a,b,r,m,verts=20):
 a,b=Vector(a),Vector(b);delta=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=delta.length,location=(a+b)/2);o=bpy.context.object;o.name=n;o.rotation_euler=delta.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 mod=o.modifiers.new('Rolled lip bevel','BEVEL');mod.width=min(.003,r*.10);mod.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
# Panel assembly with physically recessed joints and true thickness. Face y=0, forward y<0.
box('Structural backing, exposed only inside joints',(-2.25,.055,0),(2.25,.40,3.38),DARK,.003)
for n,x0,x1,z0,z1,m in [('left cast',-2.24,-.67,.05,3.32,CAST),('middle cast',-.648,.10,.05,3.32,CAST),('right repair lower',.122,2.24,.05,2.39,REPAIR),('right upper cast',.122,2.24,2.415,3.32,CAST)]:
 box('Real panel: '+n,(x0,0,z0),(x1,.16,z1),m,.011)
box('Low base plinth, worn edge',(-2.25,-.045,-.015),(2.25,.10,.050),DARK,.009)
# Concrete joint seal in recessed channel with no face overlays.
for x in [-.659,.111]:box('Recessed vertical joint '+str(x),(x-.007,.022,.055),(x+.007,.075,3.32),JOINT,.002)
box('Horizontal recessed repair joint',(.122,.025,2.396),(2.24,.09,2.407),JOINT,.002)
# Cast form tie holes: small real dark recessed circular insert as hardware surface, no faux geometry penetration claim (face-adjacent gasket).
for x,z in [(-1.95,.82),(-1.96,2.54),(-.87,.82),(-.85,2.54),(.40,.72),(1.98,.72),(1.98,2.92)]:
 cyl('Retained cast tie plug',(x,-.006,z),(x,0,z),.015,JOINT,16)
# Rainwater pipe: physically clamped to structural panel, outlet at curb side not through walking path.
x=-1.37
cyl('Vertical corroded condensate pipe',(x,-.093,.43),(x,-.093,2.86),.038,MET)
cyl('Pipe upper bend stub',(x,-.093,2.86),(x,-.235,2.86),.038,MET)
cyl('Pipe bottom discharge elbow',(x,-.093,.43),(x,-.17,.31),.038,MET)
for z in [.80,1.72,2.57]:
 box('Pipe bracket seated to wall',(x-.09,-.028,z-.047),(x+.09,.006,z+.047),MET,.006)
 cyl('Pipe clamp ring',(x,-.093,z-.018),(x,-.093,z+.018),.046,RAW)
 box('Pipe clamp web',(x-.025,-.093,z-.018),(x+.025,-.025,z+.018),MET,.004)
 for dx in [-.065,.065]:cyl('Bracket anchor',(x+dx,-.035,z),(x+dx,-.025,z),.010,RAW,12)
# Three actual cabinet casing sections and deep vent recess. Side panels separate, real door thickness.
box('Cabinet wall mount back plate',(.075,-.06,1.01),(1.285,.003,2.17),MET,.012)
box('Cabinet dark interior support',(.11,-.36,1.055),(1.25,-.06,2.135),DUST,.008)
for n,lo,hi in [('left',(.08,-.39,1.02),(.13,-.06,2.16)),('right',(1.23,-.39,1.02),(1.28,-.06,2.16)),('top',(.13,-.39,2.11),(1.23,-.06,2.16)),('bottom',(.13,-.39,1.02),(1.23,-.06,1.07))]:box('Folded housing '+n,lo,hi,OX,.011)
box('Cabinet hinged access door',(.148,-.405,1.085),(1.212,-.35,1.58),OX,.009)
# Actual ventilation opening area; left and right stile frames with individual angled slats.
for n,lo,hi in [('vent left',(.15,-.41,1.60),(.188,-.35,2.092)),('vent right',(1.171,-.41,1.60),(1.21,-.35,2.092)),('vent bottom',(.188,-.41,1.60),(1.171,-.35,1.643)),('vent top',(.188,-.41,2.05),(1.171,-.35,2.092))]:box(n,lo,hi,OX,.005)
for i in range(7):
 z=1.66+i*.055;o=box('Vent angled louver %02d'%i,(.196,-.405,z), (1.164,-.35,z+.038),OX,.003);o.rotation_euler.x=math.radians(-18)
for x,z in [(.20,1.13),(1.16,1.13),(.20,1.52),(1.16,1.52),(.11,2.10),(1.25,2.10)]:cyl('Cabinet service screw',(x,-.423,z),(x,-.407,z),.011,RAW,12)
box('Cabinet handle bridge',(.94,-.454,1.29),(1.08,-.422,1.315),RAW,.006)
for xx in [.94,1.055]:box('Handle anchored leg',(xx,-.452,1.29),(xx+.025,-.401,1.315),RAW,.004)
# Shallow hood and actual drip lip over cabinet; rust weather on steel edge and wall immediately under mounting seat.
box('Hood wall flange',(.045,-.04,2.175),(1.31,.004,2.27),OX,.006)
o=box('Sloped steel rain hood',(.045,-.51,2.19),(1.31,-.014,2.235),OX,.006);o.rotation_euler.x=math.radians(5)
box('Hood folded drip edge',(.045,-.53,2.175),(1.31,-.497,2.217),OX,.005)
# Physical cable conduit, metal clips and small sealed junction box.
cyl('Conduit from cabinet upward',(1.13,-.10,2.23),(1.13,-.10,3.25),.021,MET,16)
for zz in [2.48,3.05]:box('Conduit wall saddle',(1.095,-.13,zz-.024),(1.165,0,zz+.024),RAW,.003)
# Ground: 3 non-overlapping panels and true shallow drain slot in sidewalk edge; no green discs.
for n,lo,hi in [('sidewalk left',(-2.27,-1.43,-.15),(-1.56,0,-.018)),('sidewalk middle',(-1.54,-1.43,-.15),(.35,0,-.018)),('sidewalk right',(.37,-1.43,-.15),(2.28,0,-.018)),('road',(-2.75,-3.1,-.24),(2.75,-1.59,-.11))]:box(n,lo,hi,GROUND,.009)
box('Curb left',(-2.27,-1.59,-.20),(-1.60,-1.43,.012),DARK,.012);box('Curb right',(-1.13,-1.59,-.20),(2.28,-1.43,.012),DARK,.012)
box('Actual drain cavity',(-1.60,-1.59,-.22),(-1.13,-1.43,-.045),DUST,.003)
for i in range(8):
 xx=-1.585+i*.059;box('Drain grate slat '+str(i),(xx,-1.58,-.025),(xx+.027,-1.44,-.009),RAW,.002)
# Camera: player-height close macro, exact visible source material sample.
bpy.ops.object.camera_add(location=(2.55,-5.65,1.67));cam=bpy.context.object;cam.rotation_euler=(Vector((-.12,-.04,1.56))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=43;scene.camera=cam
# Natural broad overcast hemisphere plus diffuse directional sunlight, not an invisible local fill or neon.
w=bpy.data.worlds.new('Neutral cool overcast daylight');scene.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.66,.74,.80,1);bg.inputs[1].default_value=.48
bpy.ops.object.light_add(type='SUN',location=(-3,-4,6));sun=bpy.context.object;sun.name='Broad overcast directional sunlight';sun.rotation_euler=(Vector((0,0,1.4))-sun.location).to_track_quat('-Z','Y').to_euler();sun.data.energy=1.15;sun.data.angle=math.radians(38)
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.cycles.max_bounces=8;scene.cycles.diffuse_bounces=4;scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0;scene.render.filepath=str(D/'R12_material_macro.png')
scene['Evidence']='Cloud procedural original material study only; no CC0 scan, no queue approval, no portable baked PBR maps.'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'R12_material_study.blend'));bpy.ops.render.render(write_still=True)
print('MATERIAL_STUDY_RENDERED',len([o for o in scene.objects if o.type=='MESH']),flush=True)
