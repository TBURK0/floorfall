"""Floorfall R12E2F exploratory facade, original procedural study on Blender 4.3.2.
All materials and forms are authored; no third-party assets or game admission.
Dimensions metres, one 8.8 m primary structural frontage, separate alley context.
"""
# Guard before importing/resetting Blender or writing any fixed candidate output.
import os,stat,hashlib,json,struct
from pathlib import Path
R=Path(__file__).absolute().parent
assert R.name=='floorfall_cloud_r12_facade_E2F' and R.resolve(strict=True)==R
for q in [R,*R.parents]:assert stat.S_ISDIR(os.lstat(q).st_mode) and not q.is_symlink(),q
src=R/'build_facade_E2F.py';prior=R/'PARENT_SOURCE_PREFLIGHT.json'
for q in (src,prior):assert stat.S_ISREG(os.lstat(q).st_mode) and not q.is_symlink(),q
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='01b4aa626acf258be9f6881968d6f74280aaea8833c3404d473dba9647640d34'
EXPECTED_JSON=('COURT_BINDING_RECEIPT.json', 'SKYLINE_BINDING_RECEIPT.json', 'ROOF_BINDING_RECEIPT.json', 'REFUSE_BINDING_RECEIPT.json', 'BRIDGE_BINDING_RECEIPT.json', 'APERTURE_PROFILE_BINDING_RECEIPT.json', 'IVY_BINDING_RECEIPT.json', 'R5_IVY_CONTEXT_HOLD.json', 'SCAN_BINDING_RECEIPT.json', 'WET_BINDING_RECEIPT.json', 'SOURCE_RECEIPT.json', 'STAGE_TIMINGS.json')
EXPECTED_PNG=('street_eye.png','street_eye_dry.png','street_eye_damp.png','roof_macro.png','secondary_court_macro.png')
BLEND='facade_r12E2F.blend';LOG=R/'render_actual.log'
for name in (*EXPECTED_JSON,*EXPECTED_PNG,BLEND,BLEND+'1',BLEND+'2',BLEND+'@','ACTUAL_EXPLORATORY_RECEIPT.json'):
 assert not os.path.lexists(R/name),('candidate output already exists',name)
# Launcher uses noclobber to create this exact new log once, before Blender starts.
assert os.environ.get('FLOORFALL_E2F_EXCLUSIVE_LOG')==str(LOG) and stat.S_ISREG(os.lstat(LOG).st_mode) and not LOG.is_symlink()
def write_json(name,payload):
 assert name in EXPECTED_JSON and not os.path.lexists(R/name),name
 with (R/name).open('x',encoding='utf-8')as fh:json.dump(payload,fh,indent=2);fh.flush();os.fsync(fh.fileno())
def render_checked(name):
 assert name in EXPECTED_PNG and not os.path.lexists(R/name),name
 s.render.filepath=str(R/name);bpy.ops.render.render(write_still=True)
 q=R/name;assert stat.S_ISREG(os.lstat(q).st_mode) and not q.is_symlink() and q.stat().st_size>1024
 with q.open('rb')as fh:
  h=fh.read(33);assert h[:8]==b'\x89PNG\r\n\x1a\n' and h[12:16]==b'IHDR' and struct.unpack('>II',h[16:24])==(1920,1080),name
import bpy, math, random, time, importlib.util
from mathutils import Vector
from math import sin,cos,pi
random.seed(41)
T0=time.perf_counter();STAGES={}
def stage(label):
 STAGES[label]=time.perf_counter()-T0;print("E2_STAGE",label,round(STAGES[label],3),flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
texture_anchor=bpy.data.objects.new("Shared world metric material origin",None);s.collection.objects.link(texture_anchor);texture_anchor.hide_render=True
# Sculpted materials: decimetre colour fields, vertical runoff and mm-scale aggregate.
def mat(name,colors,rough=.75,metal=0,scale=3,streak=0,detail=55,bump=.018):
 m=bpy.data.materials.new(name);m.use_nodes=True; m.diffuse_color=(*colors[1],1)
 nt=m.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
 bs.inputs['Metallic'].default_value=metal
 tc=n.new('ShaderNodeTexCoord');tc.object=texture_anchor; base=n.new('ShaderNodeTexNoise');base.inputs['Scale'].default_value=scale;base.inputs['Detail'].default_value=4;base.inputs['Roughness'].default_value=.73;l.new(tc.outputs['Object'],base.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB'); cr=ramp.color_ramp;cr.elements[0].position=.12;cr.elements[0].color=(*colors[0],1);cr.elements[1].position=.86;cr.elements[1].color=(*colors[2],1);cr.elements.new(.5).color=(*colors[1],1);l.new(base.outputs['Fac'],ramp.inputs[0])
 out=ramp.outputs['Color']
 if streak:
  vm=n.new('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(5,5,.16);l.new(tc.outputs['Object'],vm.inputs[0])
  ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.1;ns.inputs['Detail'].default_value=3;l.new(vm.outputs[0],ns.inputs['Vector'])
  sr=n.new('ShaderNodeValToRGB');sr.color_ramp.elements[0].position=.4;sr.color_ramp.elements[0].color=(0.045,.055,.037,1);sr.color_ramp.elements[1].position=.7;sr.color_ramp.elements[1].color=(.75,.69,.52,1);l.new(ns.outputs['Fac'],sr.inputs[0])
  mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=streak;l.new(out,mix.inputs[1]);l.new(sr.outputs['Color'],mix.inputs[2]);out=mix.outputs[0]
 # Local mineral dampness begins at the two real facade downpipes and fades at 2.8m.
 if name in ('Form-cast mineral concrete','Repaired pale precast'):
  xyz=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Object'],xyz.inputs[0])
  def mathnode(op,a,b=None):
   q=n.new('ShaderNodeMath');q.operation=op
   if hasattr(a,'node'):l.new(a,q.inputs[0])
   else:q.inputs[0].default_value=a
   if b is not None:
    if hasattr(b,'node'):l.new(b,q.inputs[1])
    else:q.inputs[1].default_value=b
   return q.outputs[0]
  dx=mathnode('MINIMUM',mathnode('ABSOLUTE',mathnode('SUBTRACT',xyz.outputs['X'],-4.27)),mathnode('ABSOLUTE',mathnode('SUBTRACT',xyz.outputs['X'],4.24)))
  xd=mathnode('MAXIMUM',0,mathnode('SUBTRACT',1,mathnode('MULTIPLY',dx,2.8)))
  yd=mathnode('MAXIMUM',0,mathnode('SUBTRACT',1,mathnode('MULTIPLY',mathnode('ABSOLUTE',xyz.outputs['Y']),3.0)))
  zd=mathnode('MINIMUM',1,mathnode('MAXIMUM',0,mathnode('SUBTRACT',1,mathnode('MULTIPLY',xyz.outputs['Z'],.35))))
  fct=mathnode('MULTIPLY',mathnode('MULTIPLY',mathnode('MULTIPLY',xd,yd),zd),.75)
  local=n.new('ShaderNodeMixRGB');local.blend_type='MULTIPLY';l.new(fct,local.inputs[0]);l.new(out,local.inputs[1]);local.inputs[2].default_value=(.18,.27,.13,1);out=local.outputs[0]
 l.new(out,bs.inputs['Base Color'])
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=detail;noise.inputs['Detail'].default_value=3.2;noise.inputs['Roughness'].default_value=.72;l.new(tc.outputs['Object'],noise.inputs['Vector'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.36;b.inputs['Distance'].default_value=bump;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal'])
 rm=n.new('ShaderNodeMapRange');rm.inputs['From Min'].default_value=.05;rm.inputs['From Max'].default_value=.95;rm.inputs['To Min'].default_value=max(0,rough-.18);rm.inputs['To Max'].default_value=min(1,rough+.13);l.new(noise.outputs['Fac'],rm.inputs[0]);l.new(rm.outputs[0],bs.inputs['Roughness'])
 return m
C=mat('Form-cast mineral concrete',[(.105,.111,.092),(.26,.25,.203),(.48,.43,.33)],.83,0,2.5,.45,58,.023)
C2=mat('Repaired pale precast',[(.12,.12,.109),(.29,.29,.25),(.55,.53,.45)],.79,0,3.5,.22,64,.017)
D=mat('Damp lower mineral concrete',[(.045,.055,.032),(.12,.14,.084),(.25,.27,.14)],.84,0,4,.55,75,.021)
S=mat('Oxidized rolled steel',[(.021,.025,.022),(.12,.081,.042),(.28,.145,.052)],.61,.6,8,.35,75,.012)
SS=mat('Scuffed dark galvanised steel',[(.019,.024,.022),(.075,.089,.084),(.31,.32,.30)],.45,.72,7,.2,95,.007)
P=mat('Faded teal maintenance enamel',[(.022,.042,.038),(.075,.137,.117),(.22,.29,.22)],.59,.35,5,.4,52,.01)
O=mat('Old faded ochre paint',[(.09,.055,.015),(.24,.145,.032),(.52,.32,.07)],.67,.23,6,.34,65,.01)
RUST=mat('Sheet repair umber',[(.055,.029,.011),(.20,.10,.042),(.38,.23,.114)],.64,.48,8,.3,70,.015)
GL=mat('Dull sealed laminated window',[(.018,.025,.022),(.063,.085,.079),(.11,.14,.126)],.33,.19,3,.2,48,.003)
AS=mat('Asphalt aggregate wet patches',[(.022,.026,.025),(.065,.074,.071),(.15,.16,.145)],.57,0,5,0,100,.018)
WET=mat('Standing damp mineral asphalt',[(.012,.022,.021),(.026,.043,.038),(.07,.087,.076)],.24,0,8,0,85,.004)
RUB=mat('Black cable insulation',[(.009,.012,.01),(.027,.03,.027),(.065,.07,.060)],.62,0,6,0,85,.004)
PAPER=mat('Faded paper handmade glyphs',[(.24,.20,.12),(.54,.48,.30),(.75,.65,.43)],.85,0,8,.12,95,.002)
CANVAS=mat('Sagging old tarpaulin',[(.055,.069,.038),(.15,.165,.09),(.28,.29,.15)],.89,0,5,.4,95,.012)
BAG=mat('Scuffed refuse polymer',[(.008,.009,.009),(.028,.031,.029),(.11,.12,.105)],.38,0,7,0,42,.008)
GROUND=mat('Small stone debris',[(.06,.05,.041),(.17,.14,.1),(.30,.26,.19)],.9,0,6,0,70,.013)
MOSS=mat('Grounded small plant leaves',[(.015,.033,.012),(.075,.13,.033),(.22,.25,.09)],.8,0,5,0,45,.009)
LAMP=bpy.data.materials.new('Pale yellow practical lens');LAMP.use_nodes=True; bs=LAMP.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.92,.75,.44,1);bs.inputs['Emission Color'].default_value=(1,.76,.39,1);bs.inputs['Emission Strength'].default_value=4
def collection(name):
 c=bpy.data.collections.new(name);s.collection.children.link(c);return c
struct=collection('01 loadbearing and aperture shells');detail=collection('02 frames, shop thresholds and shutters');service=collection('03 power and water utilities');decor=collection('04 street surface and refuse');context=collection('05 real secondary context masses');lighting=collection('06 practical and daylight')
def link(obj,col):
 for c in list(obj.users_collection):c.objects.unlink(obj)
 col.objects.link(obj); return obj
def box(n,loc,dim,m,col=struct,bevel=.012):
 # Direct metric cube, same physical bounds and bevel semantics without global bpy.ops invalidation.
 hx,hy,hz=(v/2 for v in dim); vv=[(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),(-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
 ff=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 me=bpy.data.meshes.new(n);me.from_pydata(vv,[],ff);me.update();o=bpy.data.objects.new(n,me);o.location=loc;col.objects.link(o)
 if bevel: mod=o.modifiers.new('Actual eased manufacturing edge','BEVEL');mod.width=min(bevel,min(dim)*.20);mod.segments=2;mod.limit_method='ANGLE';mod.harden_normals=True; o.modifiers.new('Weighted face normals','WEIGHTED_NORMAL')
 o.data.materials.append(m);return o
def bounds(n,x0,x1,y0,y1,z0,z1,m,col=struct,b=.012):
 assert x1>x0 and y1>y0 and z1>z0
 return box(n,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),m,col,b)
# Actual isolated equality benchmark for exact Blender4.3.2 (14 cases and all six n).
CYLDIR=R.parent/'floorfall_cloud_r12_direct_cylinder_preflight';CYLSRC=CYLDIR/'direct_cylinder.py';CYLPROOF=CYLDIR/'actual_20261225T084750_75d0f746-39f1-44dc-8b7c-b6ff471f5733'/'ACTUAL_EQUALITY_BENCHMARK.json'
def filehash(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert filehash(CYLSRC)=='4797de91292acb46931a63b135cf3431c4acd7ce9905c1bc2db2396aa3465f31' and filehash(CYLPROOF)=='947ecab807b2a3d4a6f8ddaf3b0625ede2d4c1eb25d78e6b5ce921df06a22141'
cspec=importlib.util.spec_from_file_location('verified_direct_cylinder',CYLSRC);cmod=importlib.util.module_from_spec(cspec);cspec.loader.exec_module(cmod);CF=cmod.CylinderFactory();CYLCOUNT=0
# All old context.object consumers immediately follow their own torus/ico-sphere operators; no cylinder selection dependency.
# Geometry/loop order/UV/material/endpoint math are preserved by the actual calibrated helper; no scene-scale speed claim yet.
def cyl(n,a,b,r,m,col=service,vertices=16):
 global CYLCOUNT
 o=CF.create(n,a,b,r,m,col,vertices);CYLCOUNT+=1;return o
def cable(n,points,r,m=RUB,col=service):
 cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=12;cv.bevel_resolution=2;cv.bevel_depth=r;sp=cv.splines.new('POLY');sp.points.add(len(points)-1)
 for p,q in zip(sp.points,points):p.co=(*q,1)
 ob=bpy.data.objects.new(n,cv);col.objects.link(ob);ob.data.materials.append(m);return ob
# Exact source-only named aperture profiles, independently scoped E1E literal and synthetic host proofs.
PFDIR=R.parent/'floorfall_cloud_r12_facade_profiles_R1B';PFSRC=PFDIR/'facade_profiles.py';PFPROOF=PFDIR/'SOURCE_PROOF.json'
assert filehash(PFSRC)=='d70840528c0c7231e3044b94c364713de49c2c711a397d83b1574c2a5addfff0' and filehash(PFPROOF)=='3341a012799782ad6c2cca94193b16e9e1102f579fb6a1daf628e2a0552787aa'
import sys
pfspec=importlib.util.spec_from_file_location('verified_facade_profiles',PFSRC);PF=importlib.util.module_from_spec(pfspec);sys.modules[pfspec.name]=PF;pfspec.loader.exec_module(PF)
PROFILE_ROWS=[];PROFILE_ROLE={'SS':SS,'S':S,'P':P,'RUST':RUST,'GL':GL}
NEAR_PROFILE_SELECTION={'L1_mixed':(0,1),'L2_shifted':(0,1)}
MID_PROFILE_SELECTION={('Depth1North',1):(0,1),('Depth1North',3):(0,1),('Depth1South',1):(0,1,2),('Depth1South',4):(0,1,2),('Depth2North',2):(0,1,2),('Depth2North',4):(0,1,2)}
def emit_aperture_profile(name,li,bi,a,b,lo,hi,mode,y0,orient,col):
 p=PF.profile_for(name,li,bi,a,b,lo,hi,mode)
 if p is None:return False
 parts=PF.assemble(p);source_proof=PF.pure_check(p,parts)
 for q in parts:
  x,d,z=q.center;box(f'{name}_L{li}_Bay{bi}_profile_{q.name}',(x,y0+orient*d,z),q.dimensions,PROFILE_ROLE[q.role],col,q.bevel)
 # New formed drain lip is entirely below/outside replacement frame (d<.035; z<lo−.008), with real cast host seat.
 # Gallery sliding door already has actual landing threshold, so do not duplicate the old sill.
 if p.variant!='gallery_sliding_door':
  ya=y0+orient*(-.23);yb=y0+orient*.025
  bounds(f'{name}_L{li}_Bay{bi}_profile_real_drain_sill',a-.05,b+.05,min(ya,yb),max(ya,yb),lo-.105,lo-.015,C2,col,.008)
 PROFILE_ROWS.append({'bank':name,'level':li,'bay':bi,'variant':p.variant,'actual_source_parts':len(parts),'aperture_m':[a,b,lo,hi],'source_host_proof':source_proof,'real_drain_sill_not_duplicate':p.variant!='gallery_sliding_door'})
 return True

def plate(n,x,y,z,w,h,m=SS):
 return box(n,(x,y,z),(w,.04,h),m,service,.008)
def bolts(n,x,y,z,w,h):
 for i,dx in enumerate((-w/2+.05,w/2-.05)):
  for j,dz in enumerate((-h/2+.05,h/2-.05)):
   cyl(n+f'_bolt{i}{j}',(x+dx,y-.035,z+dz),(x+dx,y+.01,z+dz),.019,S,service,8)
# primary street facade x[-4.4,4.4], y[0,3.1], public way y<0.
# Actual cast slab partitions, no opaque surface behind recess windows except installed receiver.
def wallrow(n,x0,x1,z0,z1,openings,y=0,dep=.36,m=C,col=struct):
 pos=x0
 for i,(a,b,lo,hi,mode) in enumerate(openings):
  if a>pos:
   if n=='G_shop' and abs(pos-2.26)<1e-8 and abs(a-2.77)<1e-8:
    # Actual local replaced cast insert beside the old electrical housing, not a bright material decal.
    xa,xb=2.54,2.70;za,zb=.45,.80
    bounds(f'{n}_pier_{i}_left',pos,xa,y,y+dep,z0,z1,m,col,.008)
    bounds(f'{n}_pier_{i}_right',xb,a,y,y+dep,z0,z1,m,col,.008)
    bounds(f'{n}_pier_{i}_lower',xa,xb,y,y+dep,z0,za,m,col,.006)
    bounds(f'{n}_pier_{i}_upper',xa,xb,y,y+dep,zb,z1,m,col,.006)
    bounds('Actual local rough cast repair electrical pier',xa,xb,y+.012,y+dep,za,zb,m,col,.004)
   else:bounds(f'{n}_pier_{i}',pos,a,y,y+dep,z0,z1,m,col,.015)
  if lo>z0:bounds(f'{n}_sill_{i}',a,b,y,y+dep,z0,lo,m,col,.012)
  if hi<z1:bounds(f'{n}_head_{i}',a,b,y,y+dep,hi,z1,m,col,.012)
  # Only named near upper profiles, leave existing ivy/utility-host bays unchanged.
  if n in NEAR_PROFILE_SELECTION and i in NEAR_PROFILE_SELECTION[n]:
   li=1 if n=='L1_mixed'else 2
   if emit_aperture_profile(n,li,i,a,b,lo,hi,mode,y,1,detail):pos=b;continue
  # window build real casings 70mm width, recessed .20m, concrete lip and sill.
  if mode!='open':
   for k,x in enumerate((a+.045,b-.045)):box(f'{n}_jamb{i}_{k}',(x,y+.13,(hi+lo)/2),(.09,.18,hi-lo),SS,detail,.008)
   for k,z in enumerate((lo+.045,hi-.045)):box(f'{n}_frame{i}_{k}',((a+b)/2,y+.13,z),(b-a-.18,.18,.09),SS,detail,.008)
   box(f'{n}_sillCap{i}',((a+b)/2,y-.055,lo-.045),(b-a+.17,.50,.095),C2,detail,.015)
   if mode=='shutter':
    step=.105
    for j in range(max(1,int((hi-lo-.15)/step))):
     z=lo+.10+j*step;box(f'{n}_fold{i}_{j}',((a+b)/2,y+.09,z),(b-a-.20,.055,.073),P if j%6 else S,detail,.009)
    box(f'{n}_shutterHood{i}',((a+b)/2,y-.03,hi+.095),(b-a+.12,.28,.18),S,detail,.023)
   elif mode=='board':
    box(f'{n}_repairBoard{i}',((a+b)/2,y+.225,(lo+hi)/2),(b-a-.2,.045,hi-lo-.15),RUST,detail,.004)
    for j in range(2):box(f'{n}_strut{i}{j}',((a+b)/2,y+.06,lo+.25+j*(hi-lo-.5)),(b-a-.2,.045,.09),S,detail,.004)
   else:
    mid=(a+b)/2
    for j,(l,h) in enumerate(((a+.10,mid-.036),(mid+.036,b-.10))):
     box(f'{n}_pane{i}_{j}',((l+h)/2,y+.237,(lo+hi)/2),(h-l,.022,hi-lo-.14),GL if not(mode=='mixed' and j==1)else P,detail,.004)
    box(f'{n}_mullion{i}',(mid,y+.14,(lo+hi)/2),(.072,.18,hi-lo-.15),SS,detail,.007)
  pos=b
 if pos<x1:bounds(n+'_endpier',pos,x1,y,y+dep,z0,z1,m,col,.015)
# ground front depth and an actual shop door, not floor-height window.
wallrow('G_shop',-4.4,4.4,.15,3.16,[(-3.94,-1.38,.15,2.64,'shutter'),(-.96,.05,.15,2.43,'open'),(.50,2.26,.67,2.57,'mixed'),(2.77,3.94,.85,2.38,'board')])
bounds('base_slab',-4.4,4.4,0,3.12,-.16,.15,C2)
bounds('ground_right_return',4.04,4.40,.36,3.12,.15,3.16,C)
bounds('ground_left_return',-4.4,-4.04,.36,3.12,.15,3.16,C)
bounds('back_ground',-4.04,4.04,2.80,3.12,.15,3.16,C2)
bounds('real_entry_floor',-1.10,.17,-.25,.36,.08,.15,C2,detail)
# open doorway frame and dark receiving walls with location of light on jamb.
for x in (-1.005,.095):box('Entry heavy jamb',(x,-.025,1.31),(.09,.25,2.32),SS,detail)
box('Entry lintel',(-.455,-.02,2.47),(1.19,.25,.095),SS,detail)
bounds('door real interior return L',-.96,-.82,.36,1.18,.15,2.43,D)
bounds('door real interior return R',-.09,.05,.36,1.18,.15,2.43,C2)
# upper 3 distinct mass layers; real 8.8m long primary body, different fenestration.
bounds('structural floor 1',-4.4,4.4,-.12,3.12,3.16,3.36,C2)
wallrow('L1_mixed',-4.4,4.4,3.36,6.34,[(-3.88,-2.09,4.26,5.82,'pane'),(-1.82,-.34,3.60,5.82,'mixed'),(.32,2.02,4.17,5.84,'pane'),(2.81,3.99,4.26,5.75,'board')])
bounds('L1 rear',-4.04,4.04,2.8,3.12,3.36,6.34,C)
for a,b in [(-4.4,-4.04),(4.04,4.4)]:bounds('L1 real end return',a,b,.36,3.12,3.36,6.34,C)
bounds('structural floor2',-4.4,4.4,-.09,3.12,6.34,6.56,C)
wallrow('L2_shifted',-4.4,4.4,6.56,9.40,[(-3.95,-2.58,7.38,8.96,'mixed'),(-1.73,.54,7.38,8.96,'pane'),(1.18,2.19,7.38,8.96,'board'),(2.72,4.02,7.38,8.96,'pane')],m=C2)
bounds('L2 rear',-4.04,4.04,2.8,3.12,6.56,9.4,C2)
for a,b in [(-4.4,-4.04),(4.04,4.4)]:bounds('L2 real end return',a,b,.36,3.12,6.56,9.4,C2)
bounds('roof main',-4.4,4.4,-.12,3.12,9.4,9.62,C2)
# stepped service crown with closed side returns
wallrow('Setback crown',-2.92,2.64,9.62,12.12,[(-2.6,-1.16,10.35,11.58,'board'),(-.78,.76,10.35,11.58,'pane')],y=.66,dep=.30,m=C2)
bounds('crown rear',-2.92,2.64,2.77,3.05,9.62,12.12,C2)
for a,b in [(-2.92,-2.62),(2.34,2.64)]:bounds('crown return',a,b,.96,2.77,9.62,12.12,C2)
bounds('crown cap',-3.03,2.77,.55,3.14,12.12,12.33,C2)
for a,b in [(-4.4,-2.92),(2.64,4.4)]:bounds('Roof interrupted curb',a,b,-.1,.14,9.62,10.11,C)
# actual primary panel seams, vertical column repairs and drip edges localized.
for x in [-4.18,-2.03,.21,2.40,4.18]:
 for z in (3.42,6.61):
  if abs(x-2.40)<1e-8 and z==6.61:continue # replace one local seam with real planted niche/aging, exact source ivy mesh would penetrate old seam
  box('repaired vertical cast seam',(x,-.025,z+1.32),(.075,.055,2.64),C2,detail,.005)
for x in [-4.16,2.44]:
 box('Sheltered damp lower pier',(x,-.006,.46),(.16,.018,.63),D,detail,.002)
# shop awning: true sheet ribs, thick hem, angled structure with braces and supports.
def canopy(x0,x1,h,depth):
 for j in range(int((x1-x0)/.14)+1):
  x=x0+j*.14
  o=box('Corrugated awning folded pan',(x,-depth/2,h-.06),(.135,depth,.046),S if j%5 else RUST,detail,.007);o.rotation_euler.x=math.radians(7)
  o=box('Corrugation raised fold',(x+.044,-depth/2,h-.035),(.022,depth,.055),SS,detail,.005);o.rotation_euler.x=math.radians(7)
 box('Rolled awning front edge',((x0+x1)/2,-depth,h-.13),(x1-x0+.16,.10,.13),P,detail,.018)
 for x in (x0+.12,x1-.12,(x0+x1)/2):cyl('Anchored diagonal steel awning brace',(x,-.035,h-.48),(x,-depth+.06,h-.14),.025,S)
canopy(-4.06,-1.23,2.94,1.05)
canopy(.36,2.27,2.92,.65)
# balcony physical slab, separate baluster/capping, worn steel diagonal fire-ladder
def balcony(n,a,b,z,dep=.69):
 bounds(n+'_slab',a,b,-dep,.02,z,z+.15,C2,detail)
 for x in (a+.045,b-.045):
  cyl(n+'_sidehandrail',(x,-dep+.04,z+1.10),(x,-.03,z+1.10),.027,SS)
  cyl(n+'_brace',(x,-.06,z-.56),(x,-dep+.12,z+.025),.035,S)
 cyl(n+'_front rail',(a,-dep+.04,z+1.10),(b,-dep+.04,z+1.10),.033,SS)
 cyl(n+'_bottom rail',(a,-dep+.04,z+.26),(b,-dep+.04,z+.26),.025,S)
 for i in range(math.ceil((b-a)/.22)+1):
  x=a+min(b-a,i*.22);cyl(n+'_baluster',(x,-dep+.04,z+.15),(x,-dep+.04,z+1.10),.017,SS)
balcony('L1 service gallery',-2.00,-.23,3.48,.78)
balcony('L2 outer landing',1.12,4.16,6.62,.63)
# fire ladder outside pedestrian clearance, anchors at balcony support points.
for x in (3.74,4.04):
 cyl('Roof access ladder upright',(x,-.25,6.73),(x,-.25,9.95),.027,S)
 for z in (7.1,8.53,9.54):cyl('Ladder wall anchor',(x,-.03,z),(x,-.25,z),.025,SS)
for i in range(12):
 z=6.83+.26*i;cyl('Ladder tread',(3.74,-.25,z),(4.04,-.25,z),.020,SS)
# utility AC with physical case and vents, actual impeller spokes inside circular ring.
def ac(name,x,z,w=.70,h=.56):
 y=-.29;box(name+'_case',(x,y,z),(w,.50,h),P,service,.027)
 box(name+'_rear_mount',(x,-.04,z),(.88*w,.10,.86*h),S,service,.008)
 for dx in (-w*.37,w*.37):
  cyl(name+'_support',(x+dx,-.045,z-h*.62),(x+dx,-.49,z-h*.46),.029,SS)
  plate(name+'_shoe',x+dx,-.02,z-h*.62,.095,.16)
 r=min(w,h)*.39
 bpy.ops.mesh.primitive_torus_add(major_segments=32,minor_segments=8,location=(x,y-.26,z),rotation=(pi/2,0,0),major_radius=r,minor_radius=.018);o=bpy.context.object;o.name=name+'_fan rolled ring';o.data.materials.append(SS);link(o,service)
 cyl(name+'_fan inset',(x,y-.273,z),(x,y-.245,z),r-.02,RUB)
 cyl(name+'_hub',(x,y-.30,z),(x,y-.265,z),.064,S,service,16)
 for i in range(7):
  a=2*pi*i/7; x2=x+cos(a+.28)*r*.86;z2=z+sin(a+.28)*r*.86
  o=box(name+'_fan blade',((x+x2)/2,y-.28,(z+z2)/2),(r*.85,.012,.055),SS,service,.006);o.rotation_euler.y=-a-.28
 for i in range(5):
  zz=z-r*.75+i*r*.375; rr=math.sqrt(max(.002,r*r-(zz-z)**2));cyl(name+'_guard',(x-rr,y-.30,zz),(x+rr,y-.30,zz),.009,S,service,8)
ac('Lower exhaust',2.50,3.80,.61,.49)
ac('High fan',-.86,7.03,.62,.45)
ac('Deep rear fan',-3.44,6.00,.74,.52)
# junctions and drainpipe grouped along actual piers, attached via plates/clips.
plate('Electrical main plate',2.40,-.045,1.51,.47,.75,S);box('Electrical switch enclosure',(2.40,-.17,1.51),(.43,.24,.67),P,service,.025);bolts('Electrical',2.40,-.29,1.51,.43,.67)
box('Low junction cover',(2.40,-.19,1.29),(.31,.05,.15),S,service,.009)
# Actual upper electrical reroute around measured ivy growth: clear three upper axes while retaining existing cabinet origins.
for x,xx in zip((2.32,2.40,2.48),(2.64,2.70,2.76)):
 cable('Power routed copper jacket',[(x,-.18,1.87),(x,-.09,2.24),(xx,-.09,2.64),(xx,-.09,5.84)],.025,SS)
 plate('Cable lower P clamp',x,-.04,2.25,.075,.075,S)
for z in (3.20,4.4,5.6):box('Seated common grouped power cable clamp',(2.70,-.045,z),(.20,.10,.075),S,service,.005)
for x in (-4.27,4.24):
 cyl('Vertical rainwater stack',(x,-.09,.07),(x,-.09,9.59),.055,S)
 for z in (1.32,3.08,4.82,6.52,8.22):
  plate('Drain clamp plate',x,-.02,z,.19,.10,SS);cyl('Drain clamp ring',(x,-.09,z-.025),(x,-.09,z+.025),.071,SS)
 cable('Drain curved toe',[(x,-.09,.37),(x,-.11,.19),(x,-.29,.09),(x,-.46,.07)],.055,S)
# Two distinct lightweight cable groups. Every wire endpoint lies within actual dedicated steel plate.
for xa,za,xb,zb,diameters,sags in [(-3.82,3.24,-3.49,3.49,(.010,.007,.011),(.35,.43,.28)),(-.11,6.35,.28,6.55,(.009,.006,.007,.011),(.56,.45,.61,.39)),(3.47,3.38,3.22,3.64,(.013,.008,.006),(.47,.60,.41))]:
 for x0,y0,z0 in [(xa,-.048,za),(xb,-5.55,zb)]:
  box('Actual cross-alley cable wall plate',(x0+.058,y0,z0+.055),(.27,.09,.25),S,service,.008)
 for i,(radius,sag) in enumerate(zip(diameters,sags)):
  xx=xa+.040*i; dx=xb+.040*i; dz=.035*i; pts=[]
  for j in range(24):
   t=j/23;pts.append((xx*(1-t)+dx*t,-.085-5.42*t,(za+dz)*(1-t)+(zb+dz)*t-sag*4*t*(1-t)))
  cable('Asymmetric thin owned utility wire',pts,radius)
  for xx0,y0,z0 in [(xx,-.095,za+dz),(dx,-5.505,zb+dz)]:
   cyl('Cable terminal eye and stain',(xx0,y0-.025,z0),(xx0,y0+.025,z0),radius*1.75,SS,service,12)
# practical pale lamp and real glyph sign, one practical source
box('Wall mounted practical enclosure',(.15,-.14,2.16),(.21,.18,.20),S,service,.022);box('Pale lens',(.15,-.245,2.16),(.13,.028,.115),LAMP,service,.012)
light=bpy.data.lights.new('Single owned pale area practical','AREA');light.energy=28;light.color=(1,.79,.51);light.shape='RECTANGLE';light.size=.15;light.size_y=.12;o=bpy.data.objects.new(light.name,light);lighting.objects.link(o);o.location=(.15,-.27,2.16);o.rotation_euler=Vector((0,-1,-.18)).to_track_quat('-Z','Y').to_euler()
# perpendicular hung blade, authentic visible support arms. Invented glyphs built from angular strokes, not copied script.
x=.33; y=-.61; z=2.77
box('Blade sign outer pressed frame',(x,y,z),(.105,.73,1.13),S,detail,.026)
for sx in (-1,1):
 box('Blade sign enamel face',(x+sx*.057,y,z),(.014,.64,1.01),P,detail,.008)
 for i,pattern in enumerate([[(0,0),(1,0),(1,.6),(.35,.6),(.35,1)],[(0,1),(.5,.4),(1,1)],[(0,0),(0,1),(1,1),(1,.45),(.43,.45)]]):
  for j,(a,b) in enumerate(zip(pattern,pattern[1:])):
   ay=y-.20+a[0]*.40;az=z+.33-i*.31-a[1]*.21;by=y-.20+b[0]*.40;bz=z+.33-i*.31-b[1]*.21
   cyl('Original glyph pressed strip',(x+sx*.068,ay,az),(x+sx*.068,by,bz),.018,PAPER,detail,8)
for zz in (z-.43,z+.43):cyl('Blade wall bracket', (x,-.02,zz),(x,y+.30,zz),.027,SS)
# nonemissive horizontal fascia with stylised faded glyph lines, one small torn notice.
box('Shop fascia reclaimed plate',(-2.68,-.08,3.02),(2.72,.12,.30),P,detail,.015)
for i in range(5):
 x=-3.62+i*.39
 for a,b in [((0,0),(.16,0)),((.03,.06),(.03,.18)),((.03,.18),(.19,.18)),((.16,.03),(.19,.12))]:
  cyl('Faded hand painted glyph', (x+a[0],-.151,2.91+a[1]),(x+b[0],-.151,2.91+b[1]),.010,PAPER,detail,6)
box('Torn public notice',(.25,-.024,1.52),(.15,.007,.26),PAPER,detail,.002)
# Roof service shapes anchored; vent louver, cap seam, cylindrical tank and actual feet.
box('Rooftop plant box',(3.40,1.92,10.04),(1.45,1.34,.83),P,service,.026)
for i in range(6):box('Roof louver folded vane',(3.4,1.23,9.78+i*.09),(1.22,.10,.052),SS,service,.008)
box('Roof weather cap',(3.4,1.92,10.53),(1.56,1.44,.14),C2,service,.012)
cyl('Tank barrel',(-3.58,1.80,9.84),(-3.58,1.80,11.18),.49,S,service,32)
for z in (9.93,10.37,10.98):cyl('Tank folded seam ring',(-3.58,1.80,z-.018),(-3.58,1.80,z+.018),.51,SS,service,32)
for dx in (-.27,.27):
 for dy in (-.27,.27):box('Tank seat foot',(-3.58+dx,1.8+dy,9.73),(.13,.13,.21),S,service)
# Actual pavement lane, curbs, segmented worn slabs, recessed patches visual only.
# Real road cut: surrounding rectangles meet one basin section, rather than coplanar puddle decal.
for tag,a,b,c,d in [('west',-9,-2.6,-4.77,-1.27),('east',-.9,10,-4.77,-1.27),('south',-2.6,-.9,-4.77,-2.2),('north',-2.6,-.9,-1.45,-1.27)]:
 bounds('Asphalt continuous '+tag,a,b,c,d,-.25,-.05,AS,decor,.001)
outer=[(-2.6,-2.2),(-1.75,-2.2),(-.9,-2.2),(-.9,-1.825),(-.9,-1.45),(-1.75,-1.45),(-2.6,-1.45),(-2.6,-1.825)]
inner=[(-2.43,-2.04),(-1.77,-2.10),(-1.08,-2.02),(-1.01,-1.82),(-1.16,-1.60),(-1.75,-1.56),(-2.36,-1.62),(-2.49,-1.84)]
v=[(*p,-.05)for p in outer]+[(*p,-.10)for p in inner]+[(*p,-.25)for p in outer]
faces=[]
for i in range(8):
 j=(i+1)%8;faces.extend([(i,j,j+8,i+8),(i,i+16,j+16,j)])
faces.extend([tuple(range(8,16)),tuple(reversed(range(16,24)))])
m=bpy.data.meshes.new('True recessed gutter patch');m.from_pydata(v,[],faces);m.update();o=bpy.data.objects.new(m.name,m);decor.objects.link(o);m.materials.append(AS)
# Waterline at actual slope intersection, 25mm below road, 25mm above base.
ring=[((a[0]+b[0])*.5,(a[1]+b[1])*.5)for a,b in zip(outer,inner)]
# Numerical interface clearance only: 0.2mm inward horizontally and base +0.2mm. Do not claim physically accurate wet optics.
centre=(-1.75,-1.825)
def inward(p):
 d=Vector((centre[0]-p[0],centre[1]-p[1]));d.normalize();return (p[0]+.0002*d.x,p[1]+.0002*d.y)
v=[(*inward(p),-.075)for p in ring]+[(*inward(p),-.0998)for p in inner];ff=[tuple(range(8)),tuple(reversed(range(8,16)))]+[(i,i+8,(i+1)%8+8,(i+1)%8)for i in range(8)]
m=bpy.data.meshes.new('Physical shallow rainwater');m.from_pydata(v,[],ff);m.update();o=bpy.data.objects.new(m.name,m);decor.objects.link(o)
water=bpy.data.materials.new('Shallow rainwater dielectric preview');water.use_nodes=True;pr=water.node_tree.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=(.08,.11,.095,1);pr.inputs['Roughness'].default_value=.12;pr.inputs['Metallic'].default_value=0;pr.inputs['IOR'].default_value=1.333;pr.inputs['Transmission Weight'].default_value=1.;m.materials.append(water)
# gutters are real narrow distinct asphalt surfaces
for x0,x1 in [(-9,-3.8),(-3.8,.6),(.6,4.5),(4.5,10)]:
 bounds('Gutter worn margin',x0,x1,-1.27,-.97,-.25,-.05,WET,decor,.002)
for side,(a,b,c,d) in enumerate(((-.85,0,-.97,-.85),(-5.60,-4.89,-4.89,-4.77))):
 for i in range(25):
  x0=-9+i*.8;x1=min(11.,x0+.8)
  if x1<=x0:continue
  bounds('Sidewalk slab cast joint',x0,x1,a,b,-.25,.045,C2 if i%6 else D,decor,.014)
  bounds('Curb edge separate strip',x0,x1,c,d,-.25,.075,C2,decor,.014)
# small street grate at end of drain.
box('Road drain seat',(4.24,-.64,.05),(.31,.29,.040),S,decor,.005)
for i in range(6):box('Drain grille bars',(4.12+i*.048,-.64,.08),(.019,.24,.018),SS,decor,.004)
# litter clustered by occupied threshold and wall, no route obstruction
for i,(x,y) in enumerate([(-3.55,-.35),(-3.22,-.39),(-3.82,-.59)]):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,.23));o=bpy.context.object;o.name='Collapsed tied refuse sack';o.scale=(.23,.18,.22);o.rotation_euler.z=random.uniform(-1,1)
 for v in o.data.vertices:v.co*=random.uniform(.80,1.15)
 o.data.materials.append(BAG);link(o,decor)
 for p in o.data.polygons:p.use_smooth=True
cyl('Sack twisted tie',(-3.55,-.35,.36),(-3.55,-.35,.46),.035,BAG,decor,8)
for k,(x,y) in enumerate([(2.87,-.30),(3.40,-.40)]):
 box('Rotted wooden packing box',(x,y,.18),(.46,.35,.29),RUST,decor,.010)
 for i in range(3):box('Packing crate exterior battens',(x,y-.186,.08+i*.10),(.46,.026,.07),S,decor,.004)
for i in range(24):
 x=random.uniform(-4.1,4.0);y=random.uniform(-.80,-.16)
 o=box('Small physically grounded concrete chip',(x,y,.066),(random.uniform(.04,.11),random.uniform(.035,.082),random.uniform(.02,.045)),GROUND,decor,.007);o.rotation_euler.z=random.uniform(0,pi)
# small irregular rooted weeds by wet drain, no random trees.
for j in range(10):
 x=4.03+random.uniform(-.09,.09);y=-.77+random.uniform(-.09,.09);h=random.uniform(.12,.25)
 pts=[(x,y,.044),(x+.05*sin(j),y+.03*cos(j),.044+h*.5),(x+.09*sin(j),y+.07*cos(j),.044+h)]
 cable('Rooted pioneer stem',pts,.006,MOSS,decor)
 for k in (1,2):
  a=Vector(pts[k]);b=a+Vector((.055*cos(j+k),.043*sin(j+k),.03));cyl('Pioneer narrow leaf',a,b,.012,MOSS,decor,8)
stage('primary_source_shell_and_street')
# secondary physical context with real depth irregular building widths, dark recessed panels, asymmetrically varied bays.
for i,(a,b,h) in enumerate([(-9,-4.4,8.7),(4.4,8.0,11.0)]):
 for z in [0,3.0,6.0]:
  if z+2.82>h:continue
  # back and end support make actual 2.8m volumes.
  bs=[(a+.32,b-.32,z+.76,z+2.36,'pane')] if b-a<4 else [(a+.34,a+1.65,z+.76,z+2.36,'mixed'),(b-1.65,b-.34,z+.76,z+2.36,'pane')]
  wallrow('Context north bank',a,b,z+.04,z+2.82,bs,m=C if i==0 else C2,col=context)
  bounds('Context slab',a,b,-.03,2.8,z+2.82,z+3.0,C2,context)
 bounds('Context rear',a,b,2.52,2.8,0,h,C,context)
 for x0,x1 in [(a,a+.25),(b-.25,b)]:bounds('Context end return',x0,x1,.36,2.52,0,h,C,context)
# opposing bank behind street camera, actual full depth/broken aperture surfaces along facing facade.
for idx,(a,b,h) in enumerate([(-9,-4.2,9.6),(-4.2,.7,6.7),(.7,4.8,9.2),(4.8,9.4,12.1)]):
 # front facing north, real piers and inset window strips open at y=-5.62 (reverse construction)
 for floor in range(math.floor(h/3)):
  z=floor*3; end=z+2.82
  if idx==2 and floor==0:
   # True recessed right shop: separate pier/head solids, open service door, rolled metal shutter.
   openings=[(.98,2.72,.10,2.38,'shutter'),(3.08,4.24,.045,2.28,'door')];cur=a
   for q,(l,bay_right,lo,hi,state) in enumerate(openings):
    bounds('Right shop actual pier',cur,l,-5.94,-5.6,0,end,C2,context)
    if lo>0 and state!='door':bounds('Right shop actual sill',l,bay_right,-5.94,-5.6,0,lo,C2,context)
    bounds('Right shop cast head',l,bay_right,-5.94,-5.6,hi,end,C,context)
    for xx in (l+.04,bay_right-.04):box('Right shop installed steel jamb',(xx,-5.72,(lo+hi)/2),(.08,.19,hi-lo),SS,detail,.007)
    box('Right shop installed head',((l+bay_right)/2,-5.72,hi-.04),(bay_right-l-.16,.19,.08),SS,detail,.007)
    if state=='shutter':
     for j in range(int((hi-lo-.14)/.10)):box('Right industrial rolled shutter',((l+bay_right)/2,-5.68,lo+.09+j*.10),(bay_right-l-.18,.055,.072),S if j%8==0 else P,detail,.009)
     box('Right shutter protective hood',((l+bay_right)/2,-5.51,hi+.09),(bay_right-l+.13,.17,.17),S,detail,.018)
    else:
     bounds('Right accessible shop entry floor',l,bay_right,-5.94,-5.6,-.25,.045,C2,context,.002)
     bounds('Right shop actual dark inner side L',l,l+.11,-7.05,-5.94,.045,2.2,D,context)
     bounds('Right shop actual dark inner side R',bay_right-.11,bay_right,-7.05,-5.94,.045,2.2,C2,context)
     bounds('Right shop inner receiver',l+.11,bay_right-.11,-7.13,-7.05,.045,2.2,P,context)
    cur=bay_right
   bounds('Right shop actual end pier',cur,b,-5.94,-5.6,0,end,C,context)
   # Shallow service canopy and mounted junction on right bank; no new lamp.
   for j in range(17):
    xx=.97+j*.11;o=box('Right shallow corrugated shade',(xx,-5.30,2.62),(.106,.58,.045),S,detail,.006);o.rotation_euler.x=-math.radians(8)
   box('Right canopy folded face',(1.86,-5.0,2.58),(1.98,.08,.12),P,detail,.014)
   for xx in (1.0,2.70):cyl('Right shade diagonal seated support',(xx,-5.60,2.24),(xx,-5.04,2.55),.022,S,service)
   box('Right mounted industrial service box',(4.54,-5.47,1.14),(.34,.22,.57),P,service,.022)
   box('Right cabinet rusted access strip',(4.54,-5.33,1.09),(.27,.025,.29),RUST,service,.008)
   for dx in (-.09,.09):cable('Right attached conduit',[(4.54+dx,-5.51,1.43),(4.54+dx,-5.52,2.21),(4.43+dx,-5.54,2.60),(4.43+dx,-5.55,3.14)],.021,SS,service)
   for zz in (1.8,2.37,2.89):box('Right pipe support plate',(4.43,-5.57,zz),(.30,.06,.08),S,service,.006)
   box('Right nonemissive fascia plate',(1.86,-5.57,2.73),(1.74,.05,.22),RUST,detail,.010)
  else:
   if idx==3 and floor==1:
    # Actual structural opening from upper gallery level, no opaque lower wall across door.
    bounds('Gallery door lower cast left',a,5.40,-5.94,-5.6,z,z+.78,C2,context)
    bounds('Gallery door lower cast right',6.44,b,-5.94,-5.6,z,z+.78,C2,context)
   else:bounds('Opposite lower wall',a,b,-5.94,-5.6,z,z+.78,C2 if idx%2 else C,context)
   bounds('Opposite upper wall',a,b,-5.94,-5.6,z+2.25,end,C,context)
   for x0,x1 in [(a,a+.28),((a+b)/2-.12,(a+b)/2+.12),(b-.28,b)]:bounds('Opposite real structural pier',x0,x1,-5.94,-5.6,z+.78,z+2.25,C,context)
   # Actual opening assemblies, asymmetrical inherited aperture states, never identical blank leaves.
   for bi,(x0,x1) in enumerate([(a+.28,(a+b)/2-.12),((a+b)/2+.12,b-.28)]):
    span=x1-x0;lo=z+.78;hi=z+2.25;mid=(x0+x1)/2;mode=(idx*3+floor+bi)%5
    if idx==3 and floor==1 and bi==0:
     # Two inset side leaves and genuine gallery opening; actual clear interior width .90m, height2.18m.
     for ll,rr in ((x0,5.40),(6.44,x1)):
      assert rr-ll>.25
      for xx in (ll+.036,rr-.036):box('Gallery door sidelights real jamb',(xx,-5.75,(lo+hi)/2),(.072,.16,hi-lo),SS,detail,.004)
      box('Gallery door sidelight opaque receiver',((ll+rr)/2,-5.83,(lo+hi)/2),(rr-ll-.144,.035,hi-lo-.14),GL,detail,.004)
     for xx in (5.435,6.405):box('Gallery actual open door jamb',(xx,-5.73,(z+hi)/2),(.07,.20,hi-z),SS,detail,.005)
     box('Gallery actual open door head',(5.92,-5.73,hi-.035),(.90,.20,.07),SS,detail,.005)
     bounds('Gallery door actual deep left return',5.40,5.49,-6.43,-5.94,z,hi,C2,context,.003)
     bounds('Gallery door actual deep right return',6.35,6.44,-6.43,-5.94,z,hi,C2,context,.003)
     bounds('Gallery vestibule deep receiving wall',5.49,6.35,-6.58,-6.43,z,hi,D,context,.004)
     continue
    for xx in (x0+.041,x1-.041):box('Opposite recessed frame vertical',(xx,-5.75,(lo+hi)/2),(.082,.17,hi-lo),SS,detail,.005)
    for zz in (lo+.040,hi-.040):box('Opposite real head sill channel',(mid,-5.75,zz),(span-.164,.17,.08),SS,detail,.006)
    box('Opposite formed drip sill',(mid,-5.56,lo+.037),(span+.09,.32,.073),C2,detail,.011)
    if mode==0:
     for j in range(11):box('Opposite recovered shutter slat',(mid,-5.72,lo+.11+j*.112),(span-.17,.055,.084),P if j%5 else S,detail,.005)
     box('Opposite shutter roller hood',(mid,-5.59,hi+.08),(span+.12,.20,.155),S,detail,.013)
    elif mode==1:
     box('Opposite recovered oxidized sheet leaf',(mid,-5.82,(lo+hi)/2),(span-.17,.045,hi-lo-.14),RUST,detail,.005)
     for zz in (lo+.28,hi-.25):box('Opposite reclaimed sheet fixing strip',(mid,-5.745,zz),(span-.20,.05,.06),S,detail,.004)
    else:
     xx=x0+span*(.38 if mode==2 else .55)
     for j,(leaf_left,leaf_right) in enumerate(((x0+.085,xx-.035),(xx+.035,x1-.085))):
      box('Opposite actual weathered pane',((leaf_left+leaf_right)/2,-5.83,(lo+hi)/2),(leaf_right-leaf_left,.035,hi-lo-.16),P if mode==3 and j==0 else GL,detail,.005)
     box('Opposite real unequal leaf mullion',(xx,-5.75,(lo+hi)/2),(.07,.15,hi-lo-.12),SS,detail,.005)
     if mode==4 and floor>0:
      box('Opposite local box balcony slab',(mid,-5.29,z+.72),(span+.12,.61,.16),C2,detail,.011)
      ya=-5.04
      cyl('Opposite actual balcony top rail',(x0-.04,ya,z+1.83),(x1+.04,ya,z+1.83),.019,SS,service)
      for j in range(math.ceil(span/.28)+1):
       xx=x0+min(span,.28*j);cyl('Opposite balcony baluster',(xx,ya,z+.80),(xx,ya,z+1.83),.011,S,service,12)
      for xx in (x0+.08,x1-.08):cyl('Opposite balcony rear wall brace',(xx,-5.61,z+.22),(xx,ya,z+.70),.024,S,service)
  bounds('Opposite floor slab',a,b,-8.1,-5.58,end,z+3.,C2,context)
 # Exact old Opposite rear solid omitted; secondary court source emits measured real rear partitions into this same footprint.
 for x0,x1 in [(a,a+.28),(b-.28,b)]:bounds('Opposite physical end return',x0,x1,-7.8,-5.94,0,h,C,context)
 # offset electrical cable attachment actual face
 for x,z in [(-3.8,3.43),(-.1,6.55),(3.5,3.56)]:
  if a<=x<=b:box('Opposing cable anchor',(x,-5.54,z),(.50,.10,.45),S,service)
# Distinct actual supported projecting mid-right service/fire gallery on existing structural level.
# Existing host floor edge z2.82..3.0, y−5.58. Front surface extends into lane overhead, underside2.83m.
bounds('Right gallery extension actual cast floor',4.83,7.62,-5.62,-4.72,2.83,3.00,C2,detail,.010)
for xx in (4.94,7.10):
 box('Right gallery underside seated wall plate',(xx,-5.58,2.48),(.23,.10,.32),S,service,.006)
 cyl('Right gallery real diagonal steel bracket',(xx,-5.56,2.51),(xx,-4.80,2.86),.041,SS,service,16)
 box('Right gallery bracket deck shoe',(xx,-4.80,2.85),(.21,.23,.08),S,service,.006)
for xx in (4.89,7.56):cyl('Right gallery actual side handrail',(xx,-5.60,4.03),(xx,-4.78,4.03),.025,SS,service)
for zz in (3.19,4.03):cyl('Right gallery front rail',(4.89,-4.78,zz),(7.56,-4.78,zz),.024,SS,service)
for j in range(11):
 xx=4.89+j*.267;cyl('Right gallery rail baluster',(xx,-4.78,2.99),(xx,-4.78,4.03),.016,S,service,12)
# Actual upper landing and attached access ladder: no game route claim, geometry/source accessibility only.
bounds('Right fire access upper landing',6.91,7.63,-5.62,-4.82,5.83,6.00,C2,detail,.010)
for xx in (7.02,7.44):
 cyl('Right fire access ladder rail',(xx,-4.94,2.98),(xx,-4.94,6.48),.027,SS,service)
 for zz in (3.05,5.79):
  cyl('Right fire access actual anchor',(xx,-5.58,zz),(xx,-4.94,zz),.025,S,service)
for j in range(12):
 zz=3.16+j*.256;cyl('Right fire access ladder tread',(7.02,-4.94,zz),(7.44,-4.94,zz),.018,SS,service,12)
for xx in (6.95,7.59):cyl('Right landing outer rail upright',(xx,-4.88,5.99),(xx,-4.88,6.94),.022,SS,service)
cyl('Right landing outer upper rail',(6.95,-4.88,6.94),(7.59,-4.88,6.94),.022,SS,service)
stage('near_context_and_real_gallery')
# Real extended offset street. Unlike the B/CC frontal terminal, this road continues east
# through three structural banks, two lateral turns and a distant offset receiver.
# All primary road top rectangles partition by x; sidewalks/curbs outside each lane.
road_defs=[('west',-9,-2.6,-4.77,-1.27),('east',-.9,10,-4.77,-1.27),('south',-2.6,-.9,-4.77,-2.2),('north',-2.6,-.9,-1.45,-1.27),('basin',-2.6,-.9,-2.2,-1.45),('gutter',-9,10,-1.27,-.97)]
def road(n,x0,x1,y0,y1):
 road_defs.append((n,x0,x1,y0,y1));return bounds(n,x0,x1,y0,y1,-.25,-.05,AS,context,.001)
road('Near lane continuation',10,11,-4.77,-.97)
road('Initial transverse T',11,14.1,-9.2,4.6)
road('Long alley first receding lane',14.1,20.0,-4.3,-.5)
road('Actual offset widening',20,23,-4.3,.7)
road('Long alley second receding lane',23,29.5,-3.1,.7)
road('Far real transverse T',29.5,32.6,-7.5,5.5)
road('Further side court continuing road',32.6,36.2,-.6,2.0)
road('Distant turn apron',36.2,39.2,-.6,3.2)
def walkway(n,x0,x1,y0,y1,side):
 # source measured 0.12m curb at road and actual remaining 0.83m pavement; contiguous XY partitions.
 ca,cb=(y0,y0+.12) if side=='N' else(y1-.12,y1)
 sa,sb=(cb,y1) if side=='N' else(y0,ca)
 count=math.ceil((x1-x0)/.8)
 for j in range(count):
  a=x0+j*.8;b=min(x1,a+.8)
  bounds(n+'_curb',a,b,ca,cb,-.25,.075,C2,context,.014)
  bounds(n+'_sidewalk',a,b,sa,sb,-.25,.045,C2 if j%7 else D,context,.012)
for tag,a,b,n0,n1,s0,s1 in [('Mid1',14.1,20,-.5,.45,-5.25,-4.3),('Offset',20,23,.7,1.65,-5.25,-4.3),('Mid2',23,29.5,.7,1.65,-4.05,-3.1)]:
 walkway(tag+' north ',a,b,n0,n1,'N');walkway(tag+' south ',a,b,s0,s1,'S')
# Modular physically supported bank family: front partitions true separated cast apertures,
# inset receiver, steel frame profile, shutter slats or closed repair; genuine deep rear and returns.
# orientation +1 runs into +Y, facing street south; -1 runs into -Y, facing street north.
def bank(n,x0,x1,y0,dep,orient,levels,seed,commercial=False):
 r=random.Random(seed);w=x1-x0
 def BB(label,a,b,d0,d1,z0,z1,m,col=context,bev=.012):
  yA=y0+orient*d0;yB=y0+orient*d1
  return bounds(n+'_'+label,a,b,min(yA,yB),max(yA,yB),z0,z1,m,col,bev)
 def Bx(label,x,y,z,dx,dy,dz,m,col=context):
  return box(n+'_'+label,(x,y0+orient*y,z),(dx,dy,dz),m,col,.008)
 BB('foundation',x0,x1,0,dep,-.25,.05,C2)
 z=.05
 for li,hgt in enumerate(levels):
  top=z+hgt-.20
  # Distinct bay rhythm at actual measured widths, no one identical module per floor.
  if w>5.4:
   cuts=[x0+.35,x0+w*.34,x0+w*.39,x0+w*.66,x0+w*.72,x1-.35]
   windows=[(cuts[0],cuts[1]),(cuts[2],cuts[3]),(cuts[4],cuts[5])]
  else:
   cuts=[x0+.32,x0+w*.44,x0+w*.52,x1-.30]
   windows=[(cuts[0],cuts[1]),(cuts[2],cuts[3])]
  if (n,li)in MID_PROFILE_SELECTION:windows=list(PF.cuts_for(n,li,x0,x1))
  cur=x0
  for bi,(a,b) in enumerate(windows):
   # Distinct commercial base with shutter, genuinely open service doorway, or protected receiver.
   mode=('shutter' if bi==0 else ('door'if bi==1 else'repair'))if commercial and li==0 else(('repair' if (seed+li+bi)%4==0 else'pane')if li else ('shutter'if(seed+bi)%3==0 else'pane'))
   vlo=z+(0 if mode=='door'else (.13 if mode=='shutter' else .78));vhi=top-.49
   if mode=='door':vhi=min(vhi,z+2.35)
   assert b>a and vhi>vlo and a>cur
   if n=='Depth1South' and li==0 and bi==0:
    # Actual localized old mineral patch at a lower damp cast pier, below the installed service bay.
    xa,xb=x0+.08,x0+.26;za,zb=z+.12,z+.41;assert cur<xa<xb<a
    BB(f'L{li}_pier{bi}_left',cur,xa,0,.31,z,top,C2)
    BB(f'L{li}_pier{bi}_right',xb,a,0,.31,z,top,C2)
    BB(f'L{li}_pier{bi}_lower',xa,xb,0,.31,z,za,C2)
    BB(f'L{li}_pier{bi}_upper',xa,xb,0,.31,zb,top,C2)
    BB('Actual local rough cast repair damp lower pier',xa,xb,.012,.31,za,zb,C2)
   else:BB(f'L{li}_pier{bi}',cur,a,0,.31,z,top,C2 if (seed+li)%3==0 else C)
   if vlo>z:BB(f'L{li}_sill{bi}',a,b,0,.31,z,vlo,C2)
   if vhi<top:BB(f'L{li}_head{bi}',a,b,0,.31,vhi,top,C if li%2 else C2)
   if bi in MID_PROFILE_SELECTION.get((n,li),()):
    if emit_aperture_profile(n,li,bi,a,b,vlo,vhi,mode,y0,orient,detail):cur=b;continue
   for xx in (a+.043,b-.043):Bx(f'L{li}_jamb{bi}',xx,.12,(vlo+vhi)/2,.085,.17,vhi-vlo,SS)
   Bx(f'L{li}_headframe{bi}',(a+b)/2,.12,vhi-.038,b-a-.17,.17,.076,SS)
   if mode!='door':
    Bx(f'L{li}_window_sill_{bi}',(a+b)/2,-.048,vlo-.035,b-a+.11,.40,.077,C2)
    if mode=='shutter':
     for j in range(int((vhi-vlo-.13)/.11)):Bx(f'L{li}_shutter{bi}_{j}',(a+b)/2,.13,vlo+.085+j*.11,b-a-.18,.06,.079,P if(j+seed)%8 else S)
     Bx(f'L{li}_shutterhood{bi}',(a+b)/2,-.055,vhi+.09,b-a+.11,.26,.17,S)
    else:
     mid=(a+b)/2
     for j,(q0,q1) in enumerate(((a+.10,mid-.032),(mid+.032,b-.10))):
      Bx(f'L{li}_window{bi}_{j}',(q0+q1)/2,.235,(vlo+vhi)/2,q1-q0,.03,vhi-vlo-.13,RUST if mode=='repair'and j else GL)
     Bx(f'L{li}_mullion{bi}',mid,.14,(vlo+vhi)/2,.065,.18,vhi-vlo-.13,SS)
   else:
    # Real dark vestibule with floor and side return; door left free of receiver in front.
    BB('door_left_return',a,a+.10,.31,1.18,.05,vhi,D);BB('door_right_return',b-.10,b,.31,1.18,.05,vhi,C2)
    BB('door_actual_deep_back',a+.10,b-.10,1.18,1.31,.05,vhi,P)
   cur=b
  if cur<x1:BB(f'L{li}_end_pier',cur,x1,0,.31,z,top,C)
  if n!='ApproachSouth':BB(f'L{li}_backwall',x0,x1,dep-.27,dep,z,top,C2) # Exact old ApproachSouth three rear wall boxes replaced by secondary court real partitions.
  for side_idx,(a,b) in enumerate([(x0,x0+.25),(x1-.25,x1)]):
   if side_idx==0 and n=='Depth1South' and li==0:
    # Physical refuse niche within existing building edge, NOT on the T-road or walking envelope.
    q0,q1=.43,2.96;head=z+1.52
    BB('west refuse alcove cast front pier',a,b,.31,q0,z,top,C2)
    BB('west refuse alcove cast rear pier',a,b,q1,dep-.27,z,top,C2)
    BB('west refuse alcove cast header',a,b,q0,q1,head,top,C)
    BB('west refuse alcove actual deep back',x0+.45,x0+.57,q0,q1,z,head,D)
    BB('west refuse alcove actual inner return A',x0+.25,x0+.45,q0,q0+.085,z,head,C2)
    BB('west refuse alcove actual inner return B',x0+.25,x0+.45,q1-.085,q1,z,head,C2)
   elif side_idx==0 and n=='FarCourtSouth':
    # Specific actual previously blank west-facing wall, identified by fixed D4E camera source rays.
    cur=.31
    for bi,(q0,q1) in enumerate(((.64,1.75),(2.00,3.10))):
     lo=z+(0 if li==0 and bi==1 else .74);hi=min(top-.45,z+2.35) if li==0 and bi==1 else top-.46
     assert q1>q0 and hi>lo
     BB(f'L{li}_west_return_pier{bi}',a,b,cur,q0,z,top,C2)
     if lo>z:BB(f'L{li}_west_return_sill{bi}',a,b,q0,q1,z,lo,C2)
     BB(f'L{li}_west_return_head{bi}',a,b,q0,q1,hi,top,C)
     mid=(q0+q1)/2
     for yy in (q0+.043,q1-.043):Bx(f'L{li}_west_door_or_window_jamb{bi}',x0+.10,yy,(lo+hi)/2,.14,.085,hi-lo,SS)
     Bx(f'L{li}_west_door_or_window_header{bi}',x0+.10,mid,hi-.038,.14,q1-q0-.17,.076,SS)
     if li==0 and bi==1:
      # True deep corner entrance with actual closed return walls and threshold on continuous foundation; no fake card.
      BB('west_ground_entry_inner_sideA',x0+.25,x0+.84,q0,q0+.10,z,hi,C2)
      BB('west_ground_entry_inner_sideB',x0+.25,x0+.84,q1-.10,q1,z,hi,C2)
      BB('west_ground_entry_deep_receiver',x0+.84,x0+.96,q0+.10,q1-.10,z,hi,D)
     else:
      Bx(f'L{li}_west_drain_lip{bi}',x0-.046,mid,lo-.035,.30,q1-q0+.10,.077,C2)
      if li==0:
       for j in range(int((hi-lo-.14)/.11)):Bx(f'L{li}_west_ground_shutter_{j}',x0+.13,mid,lo+.085+j*.11,.06,q1-q0-.17,.08,P if j%6 else S)
      else:
       for j,(l,r) in enumerate(((q0+.095,mid-.032),(mid+.032,q1-.095))):Bx(f'L{li}_west_recess_leaf{bi}_{j}',x0+.19,(l+r)/2,(lo+hi)/2,.032,r-l,hi-lo-.13,RUST if li==1 and bi==1 and j==0 else GL)
       Bx(f'L{li}_west_leaf_mullion{bi}',x0+.10,mid,(lo+hi)/2,.14,.064,hi-lo-.13,SS)
     cur=q1
    BB(f'L{li}_west_return_final_pier',a,b,cur,dep-.27,z,top,C)
   elif side_idx==0 and n.startswith(('LongDepth','Distal','Depth1South','Depth2North','OffsetNorth')) and li>0:
    q0=.80;q1=min(dep-.62,2.13);lo=z+.85;hi=top-.50
    assert q1>q0 and hi>lo
    BB(f'L{li}_sidefront_pier',a,b,.31,q0,z,top,C2)
    BB(f'L{li}_siderear_pier',a,b,q1,dep-.27,z,top,C)
    BB(f'L{li}_side_window_sill',a,b,q0,q1,z,lo,C2)
    BB(f'L{li}_side_window_head',a,b,q0,q1,hi,top,C)
    # Plane lies inside wall thickness, actual divided leaves and metal lining.
    xx=x0+.19;mid=(q0+q1)/2
    for j,(l,h) in enumerate(((q0+.09,mid-.035),(mid+.035,q1-.09))):
     Bx(f'L{li}_side_return_leaf{j}',xx,(l+h)/2,(lo+hi)/2,.032,h-l,hi-lo-.13,RUST if j and (li+seed)%3==0 else GL)
    for yy in (q0+.044,mid,q1-.044):Bx(f'L{li}_side_return_metal_jamb',x0+.10,yy,(lo+hi)/2,.14,.071,hi-lo,SS)
    for zz in (lo+.04,hi-.04):Bx(f'L{li}_side_return_metal_rail',x0+.10,mid,zz,.14,q1-q0-.14,.08,SS)
    Bx(f'L{li}_side_return_drain_sill',x0-.045,mid,lo-.028,.30,q1-q0+.10,.075,C2)
   else:BB(f'L{li}_sides',a,b,.31,dep-.27,z,top,C)
  BB(f'L{li}_loadbearing_plate',x0,x1,0,dep,top,top+.20,C2)
  # Alternating partial balconies clear pavement and ground route, grounded by cast slab and diagonal steel bracing.
  if li in (1,3) and (li+seed)%2:
   a,b=windows[0];balz=z+.07;BB(f'L{li}_balk_slab',a-.10,b+.10,-.69,0,balz,balz+.15,C2)
   ya=y0-orient*.65
   cyl(n+'_balcony_upper_handrail',(a-.08,ya,balz+1.10),(b+.08,ya,balz+1.10),.024,SS,service)
   for j in range(math.ceil((b-a+.16)/.25)+1):
    xx=a-.08+min(b-a+.16,.25*j);cyl(n+'_baluster',(xx,ya,balz+.15),(xx,ya,balz+1.10),.013,S,service)
   for xx in (a,b):cyl(n+'_balcony_real_brace',(xx,y0,balz-.48),(xx,ya,balz+.035),.027,S,service)
  # One distinct real AC housing attached per two levels at actual structural pier.
  if li%2==1:
   xx=x0+.18;yy=y0-orient*.19;zz=z+1.18
   box(n+'_attached_AC',(xx,yy,zz),(.42,.36,.36),P,service,.022)
   for j in range(4):box(n+'_AC actual vent folds',(xx,yy-orient*.195,zz-.11+j*.07),(.34,.05,.042),SS,service,.004)
   cyl(n+'_AC support',(xx,y0,zz-.25),(xx,yy-orient*.10,zz-.18),.022,S)
  z=top+.20
 # physically seated roof parapet and varied service volumes rather than a stack of repeated boxes.
 for a,b in [(x0,x0+.12),(x1-.12,x1)]:BB('roof_side_parapet',a,b,0,dep,z,z+.42,C)
 BB('roof front parapet',x0+.12,x1-.12,0,.13,z,z+.35,C2)
 if n=='Depth2North':
  BB('roof rear parapet west retained',x0+.12,23.925,dep-.13,dep,z,z+.35,C2)
  BB('roof rear parapet east retained',28.495,x1-.12,dep-.13,dep,z,z+.35,C2)
 else:BB('roof rear parapet',x0+.12,x1-.12,dep-.13,dep,z,z+.35,C2)
 if seed%2 and n!='Depth2North':
  a=x0+.23*w;b=min(x1-.35,a+1.55);BB('roof offset vent service room',a,b,.82,min(dep-.24,2.02),z,z+.94,C)
  Bx('roof vent face', (a+b)/2,.76,z+.48,b-a-.14,.10,.56,P)
  for j in range(5):Bx('roof folded louver',(a+b)/2,.69,z+.26+j*.10,b-a-.23,.05,.046,SS)
  BB('roof real service cap',a-.08,b+.08,.74,min(dep-.16,2.10),z+.94,z+1.06,C2)
 elif not seed%2 and n!='Depth1NorthRear':
  xx=x0+w*.63;yy=y0+orient*(dep*.52);cyl(n+'_roof seated tank',(xx,yy,z),(xx,yy,z+1.24),.44,S,service,24)
  for zz in (z+.15,z+.9):cyl(n+'_tank seam',(xx,yy,zz-.018),(xx,yy,zz+.018),.455,SS,service,24)
 # real drainpipe / wall anchors along an end pier.
 xx=x1-.14;yy=y0-orient*.08;cyl(n+'_rain pipe',(xx,yy,.05),(xx,yy,z+.30),.038,S,service)
 for zz in [1.3+3*k for k in range(len(levels))]:box(n+'_pipe clamps',(xx,y0-orient*.027,zz),(.15,.045,.09),SS,service,.005)
 return z
# First approach masses end exactly at x11 clear transverse path; their widths may differ.
bank('ApproachNorth',8,11,0,3.35,+1,[3.1,2.9,3.3],17,True)
bank('ApproachSouth',9.4,11,-5.60,3.15,-1,[3.2,3.0,3.1],22,False)
# Actual receding banks: asymmetrical heights, material families and aperture rhythm. No frontal card.
bank('Depth1North',14.1,17.75,.45,4.2,+1,[3.15,2.9,3.25,3.0],31,True)
bank('Depth1NorthRear',17.75,20,.45,3.75,+1,[3.3,3.0,2.9],40,False)
roof_host_z=bank('Depth1South',14.1,20,-5.25,3.8,-1,[3.2,3.02,2.85,3.15,2.9],32,True)
bank('OffsetNorth',20,23,1.65,3.6,+1,[3.25,3.05,2.8],43,True)
bank('OffsetSouth',20,23,-5.25,4.15,-1,[3.2,3.0,3.1,2.8],44,True)
bank('Depth2North',23,29.5,1.65,4.35,+1,[3.2,2.85,3.15,3.05,2.75],35,True)
bank('Depth2SouthA',23,26.4,-4.05,3.3,-1,[3.3,2.85,3.0],34,True)
bank('Depth2SouthB',26.4,29.5,-4.05,3.8,-1,[3.0,3.3,2.85,3.0],39,False)
# Far real court after second T, offset lanes leave actual visible route across 3.1m width.
bank('FarCourtNorth',32.6,36.2,2.0,3.4,+1,[3.2,2.9,3.0,2.7],50,True)
bank('FarCourtSouth',32.6,36.2,-.6,3.8,-1,[3.1,3.15,2.85],52,False)
# Actual smaller round recovered plaque at the new corner solid head (not another rectangular duplicate or emitter).
box('Far west corner round plaque seat',(32.605,-3.12,2.76),(.12,.36,.32),S,service,.006)
cyl('Far west corner round oxidized plaque',(32.52,-3.12,2.76),(32.61,-3.12,2.76),.29,RUST,detail,24)
for yy,zz in ((-3.19,2.68),(-3.05,2.83)):
 box('Far round sign recovered pale glyph',(32.512,yy,zz),(.018,.11,.031),PAPER,detail,.001)
 box('Far round sign short vertical glyph',(32.512,yy-.05,zz+.043),(.018,.028,.11),PAPER,detail,.001)
bank('FarCourtReturn',36.2,39.2,3.2,3.4,+1,[3.1,3.0,3.3,2.75],53,True)
# Actual distant mass blocks direct exterior stage sight at much greater depth; this is a closed 3.4m-deep corner block
# off the offset roadway, with real recessed front and two unequal side projections, not an inserted silhouette card.
for k,(z0,z1) in enumerate(((.05,3.0),(3.2,6.2),(6.4,9.3))):
 a,b=-4.6,1.0; xF=39.2;ys=[(a+.32,a+1.72),(a+2.04,a+3.48),(b-1.25,b-.26)]
 cur=a
 for j,(l,h) in enumerate(ys):
  bounds('Distant real pier',xF,xF+.32,cur,l,z0,z1,C,context)
  lo=z0+.72;hi=z1-.52
  bounds('Distant real sill',xF,xF+.32,l,h,z0,lo,C2,context);bounds('Distant real head',xF,xF+.32,l,h,hi,z1,C,context)
  box('Distant recess leaf',(xF+.23,(l+h)/2,(lo+hi)/2),(.03,h-l-.12,hi-lo-.10),GL if (k+j)%3 else P,context,.006);cur=h
 bounds('Distant end pier',xF,xF+.32,cur,b,z0,z1,C2,context)
 bounds('Distant deep floor cap',xF,42.6,a,b,z1,z1+.20,C2,context)
 for y0,y1 in ((a,a+.25),(b-.25,b)):bounds('Distant actual side return',xF+.32,42.6,y0,y1,z0,z1,C,context)
 bounds('Distant back wall',42.35,42.6,a+.25,b-.25,z0,z1,C,context)
bounds('Distant continuous building plinth',39.2,42.6,-4.6,1,-.25,.05,C2,context)
# Additional actual continuing side route to north, offset around the far block.
road('Distant lateral north turn',39.2,42.6,1.0,3.2)
# Continue beyond the previously visible receiver with actual offset street, supported full-depth banks and open lateral junctions.
road('Third deep continuation',42.6,47.5,1.0,4.7)
road('Third transverse passage',47.5,50.6,-4.0,9.0)
road('Fourth offset deep lane',50.6,58.2,3.3,7.1)
road('Fourth actual transverse passage',58.2,61.3,-2,11.0)
road('Last offset real continuation',61.3,65.0,6.0,9.8)
walkway('Long depth3 north walk',42.6,47.5,4.7,5.65,'N');walkway('Long depth3 south walk',42.6,47.5,.05,1.0,'S')
walkway('Long depth4 north walk',50.6,58.2,7.1,8.05,'N');walkway('Long depth4 south walk',50.6,58.2,2.35,3.3,'S')
walkway('Long depth5 north walk',61.3,65,9.8,10.75,'N');walkway('Long depth5 south walk',61.3,65,5.05,6.0,'S')
bank('LongDepth3North',42.6,47.5,5.65,4.4,+1,[3.1,3.25,2.85,3.0,2.92],61,True)
bank('LongDepth3South',42.6,47.5,.05,4.6,-1,[3.2,2.9,3.15,3.05],62,True)
bank('LongDepth4NorthA',50.6,54.3,8.05,4.6,+1,[3.35,3.0,3.1,2.75],63,False)
bank('LongDepth4NorthB',54.3,58.2,8.05,4.9,+1,[3.0,3.0,2.9,3.1,2.8],64,True)
bank('LongDepth4South',50.6,58.2,2.35,4.75,-1,[3.3,3.15,3.0,2.9,3.0,2.8],65,True)
bank('LongDepth5North',61.3,65,10.75,4.3,+1,[3.0,2.9,3.2,3.1],66,False)
bank('LongDepth5South',61.3,65,5.05,4.6,-1,[3.35,3.05,2.8,3.0,2.95],67,True)
# A separate urban skyline beyond the final lateral road, all grounded actual full depth, no card or fake sky cap.
bank('DistalTallCompound',65,69.3,5.05,5.1,-1,[3.4,3.1,3.25,3.0,3.1,3.0,2.8],68,False)
road('Final disclosed lateral street',65,69.3,6.0,9.8)
walkway('Final disclosed south sidewalk',65,69.3,5.05,6.0,'S')
# True secondary parallel service street and real broad rear facade replacements, exact scoped E1E source proof.
COURT_DIR=R.parent/'floorfall_cloud_r12_secondary_service_court_R3';COURT_SRC=COURT_DIR/'service_court.py';COURT_PROOF=COURT_DIR/'SOURCE_PREFLIGHT.json'
assert filehash(COURT_SRC)=='1bf6295dff93f8a4913926585ea4ed4468eb8ccdbe8d835df593de26cabe1001' and filehash(COURT_PROOF)=='34625caff6335b587bdc8a4bc26fd45c427316aec5f8ac4c1eac1f2a54a3c199'
ctspec=importlib.util.spec_from_file_location('verified_secondary_service_court',COURT_SRC);CT=importlib.util.module_from_spec(ctspec);ctspec.loader.exec_module(CT);courtproof=CT.proof();assert courtproof['state']=='SOURCE_CLEAR_SCOPED_MACRO_NOT_NATIVE_NOT_ART' and courtproof['new_same_facing_positive_volume_coplanar_pair_count']==0 and courtproof['actual_source_detail_count_with_cast_root_graph']==1156
assert not any(o.name=='Opposite rear'or o.name.startswith('Opposite rear.')or o.name in ('ApproachSouth_L0_backwall','ApproachSouth_L1_backwall','ApproachSouth_L2_backwall')for o in s.objects)
court_boxes=CT.generation()[0];court_role={'C':C,'C2':C2,'GL':GL,'P':P,'RUST':RUST,'S':S,'SS':SS,'AS':AS,'D':D};court_objs=CT.emit(bounds,court_role,context,detail);assert len(court_objs)==1715 and all(o.type=='MESH' and len(o.data.polygons)==6 for o in court_objs)
COURT_ROAD_NAMES={o.name for o,q in zip(court_objs,court_boxes)if q['kind']=='new_road'};COURT_FINE_NAMES={o.name for o,q in zip(court_objs,court_boxes)if q['kind'] in ('rear_replacement','new_shell','new_plate')and q['role'] in ('C','C2')};COURT_STEEL_NAMES={o.name for o,q in zip(court_objs,court_boxes)if q['role']=='RUST'};assert len(COURT_ROAD_NAMES)==4 and len(COURT_FINE_NAMES)==541 and len(COURT_STEEL_NAMES)==25
s.view_layers[0].update();court_bound_error=0.
for o,q in zip(court_objs,court_boxes):
 v=[tuple(o.matrix_world@p.co)for p in o.data.vertices];lo=[min(p[i]for p in v)for i in range(3)];hi=[max(p[i]for p in v)for i in range(3)];court_bound_error=max(court_bound_error,max(abs(lo[i]-q['lo'][i])for i in range(3)),max(abs(hi[i]-q['hi'][i])for i in range(3)))
assert court_bound_error<2e-5
write_json('COURT_BINDING_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_SECONDARY_COURT_SOURCE_BINDING_NOT_NATIVE_NOT_ART','source_sha256':filehash(COURT_SRC),'source_proof_sha256':filehash(COURT_PROOF),'actual_meshes':len(court_objs),'actual_base_box_bounds_max_abs_error_m':court_bound_error,'actual_new_road_source_names':sorted(COURT_ROAD_NAMES),'actual_new_cast_source_count':len(COURT_FINE_NAMES),'old_four_rear_and_three_approach_wall_declarations_omitted':True,'source_no_duplicate_original_floor_slabs':courtproof['original_existing_opposite_floor_slabs_preserved_no_duplicate_rear_bands'],'source_same_facing_positive_coplanar_pairs':courtproof['new_same_facing_positive_volume_coplanar_pair_count'],'source_rooted_aperture_details':courtproof['actual_source_detail_count_with_cast_root_graph'],'source_real_apertures':courtproof['real_apertures'],'source_clear_secondary_lane_width_m':courtproof['clear_secondary_lane_width_m'],'source_bearings':courtproof['actual_structural_mass_bearings'],'scope':'Actual emitted base boxes and exact source bearings/road partition. Full evaluated collision, native/playable routes and visual quality pending.'})
# Actual larger stepped skyline machine penthouse on a DIFFERENT adjacent selected host, not repeated decoration.
SKDIR=R.parent/'floorfall_cloud_r12_skyline_penthouse_R1B';SKSRC=SKDIR/'skyline_penthouse_r1b.py';SKPROOF=SKDIR/'SOURCE_PROOF.json'
assert filehash(SKSRC)=='ef73605876333d98f47d8c3858fd21da5aac72901f62636c770b8b991d2b3ac4' and filehash(SKPROOF)=='8a3ea9e36882c07c67fba304131e3f5f91353e8e96cff06c5ee58e9495b98b27'
skspec=importlib.util.spec_from_file_location('verified_stepped_skyline',SKSRC);SK=importlib.util.module_from_spec(skspec);skspec.loader.exec_module(SK);skproof=SK.proof();assert skproof['actual_source_rooted']==58 and not skproof['new_same_facing_coplanar_positive_overlap_faces']
host=s.objects.get('Depth1NorthRear_L2_loadbearing_plate');assert host and len(host.data.vertices)==8
v=[tuple(host.matrix_world@p.co)for p in host.data.vertices];lo=[min(p[i]for p in v)for i in range(3)];hi=[max(p[i]for p in v)for i in range(3)];assert max(abs(lo[i]-skproof['host_bounds_m'][0][i])for i in range(3))<2e-5 and max(abs(hi[i]-skproof['host_bounds_m'][1][i])for i in range(3))<2e-5
assert not any(o.name=='Depth1NorthRear_roof seated tank'or o.name.startswith('Depth1NorthRear_tank seam')for o in s.objects)
skboxes=SK.generate(9.25);SKY_FINE_NAMES=set();SKY_STEEL_NAMES=set();sk_objs=[]
for q in skboxes:
 a,b=q['lo'],q['hi'];ob=bounds(q['name']if 'name'in q else q['n'],a[0],b[0],a[1],b[1],a[2],b[2],{'C2':C2,'D':D,'S':S,'SS':SS}[q['role']],context,.004);sk_objs.append(ob)
 if q['role']=='C2':SKY_FINE_NAMES.add(ob.name)
 elif q['role']=='S':SKY_STEEL_NAMES.add(ob.name)
assert len(sk_objs)==58
write_json('SKYLINE_BINDING_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_STEPPED_SKYLINE_SOURCE_BINDING_NOT_NATIVE_NOT_ART','source_sha256':filehash(SKSRC),'source_proof_sha256':filehash(SKPROOF),'actual_meshes':58,'actual_named_host_base_bounds_m':[lo,hi],'old_exact_tank_and_two_seams_omitted':True,'source_positive_root_seat_m':skproof['actual_source_negative_grade_penetration_m'],'source_clear_front_terrace_m':skproof['front_terrace_m'],'scope':'Source proof and actual host base parity only; no engineering/gameplay or full visual claim.'})
# R2B verified standalone actual machinery on separately measured Depth2North host. No new virtual roof or duplicate slab.
RHDIR=R.parent/'floorfall_cloud_r12_roof_host_depth2north';RHSRC=RHDIR/'placement_depth2north.py';RHPROOF=RHDIR/'SOURCE_PREFLIGHT.json'
assert filehash(RHSRC)=='12f7a0e8fea51a9185b4b71d62a91eae6db49652267b89bad94793d1b1a6d983' and filehash(RHPROOF)=='3118df9c843d9d8b7451f38ef5a4e0debae158d4d8c7d65e58a19ed2ffb6e1e1'
rhspec=importlib.util.spec_from_file_location('verified_roof_r2b_host',RHSRC);RH=importlib.util.module_from_spec(rhspec);rhspec.loader.exec_module(RH);rhp=RH.proof();roofcoll=RH.emit(bpy,s);assert sum(o.type=='MESH'for o in roofcoll.objects)==111
write_json('ROOF_BINDING_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_R2B_MEASURED_ROOF_HOST_BINDING_NOT_NATIVE_NOT_ART','source_sha256':filehash(RHSRC),'source_proof_sha256':filehash(RHPROOF),'actual_module_meshes':111,'source_triangles':10100,'actual_10_root_witness_gates_passed':True,'actual_module_origin_m':rhp['module_origin_m'],'actual_source_host_bounds_m':rhp['source_host_bounds_m'],'original_vent_and_exact_rear_parapet_segment_omissions':rhp['exact_old_roof_service_objects_to_omit'],'source_clear_roof_route_min_m':rhp['minimum_route_width_m'],'scope':'Actual host base bounds and module root witnesses, source clear roof strip; no virtual host or gameplay/structural/native claim.'})
assert abs(roof_host_z-15.17)<1e-8 # original separate Depth1South roof tank remains unchanged.
stage('actual_secondary_court_stepped_skyline_and_measured_roof_module')
# Exact original authored curb-refuse mesh source in a new real recessed service alcove at the T junction.
refdir=R.parent/'floorfall_cloud_r12_curb_refuse_source';refman=refdir/'MANIFEST.json';assert filehash(refman)=='dd929a9656a8d80162b7a4b0bed0a6b0327088cf8cf151c9a82fa2e43200de20'
refmeta=json.loads(refman.read_text());assert refmeta['state']=='PURE_SOURCE_ONLY_NOT_NATIVE_NOT_ART'
for fn,row in refmeta['files'].items():
 q=refdir/fn;assert filehash(q)==row['sha256'] and q.stat().st_size==row['bytes']
rfsp=importlib.util.spec_from_file_location('verified_recess_refuse',refdir/'build_blender.py');rf=importlib.util.module_from_spec(rfsp);rfsp.loader.exec_module(rf);refcol=rf.create_collection();assert len(refcol.objects)==28 and sum(len(o.data.polygons)for o in refcol.objects)==1840
for ob in refcol.objects:ob.location=(14.55,-8.02,.05);ob.rotation_euler.z=math.pi/2
write_json('REFUSE_BINDING_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_REFUSE_SOURCE_BINDING_NOT_NATIVE_NOT_ART','source_manifest_sha256':filehash(refman),'actual_meshes':28,'actual_triangles':1840,'rigid_origin_m':[14.55,-8.02,.05],'actual_yaw_rad':math.pi/2,'source_transformed_bounds_m':[[14.113,-8.0,.05],[14.47750384769,-5.82549696832,.485375]],'actual_niche_source_host_bounds_m':[[14.10,-8.21,.05],[14.55,-5.68,1.57]],'actual_interior_clear_y_interval_m':[-8.125,-5.765],'whole_refuse_inside_building_edge_x14.1_and_out_of_T_road':True,'scope':'source-grounded 7 assemblies within actual alcove; visual/native/collision and bag tie native articulation still pending.'})
stage('extended_architecture_roof_and_refuse_module')
# Physically hosted cable families deeper than foreground, varied sag and diameter.
deep_wire_routes=[(15.4,.45,-5.25,3.10,3.15),(18.6,.45,-5.25,6.25,6.17),(24.6,1.65,-4.05,3.15,3.25),(27.8,1.65,-4.05,6.0,6.25)]
for xx,yn,ys,z0,z1 in deep_wire_routes:
 # Measured z centers from same bank-level height sums: 0.05 + sum(levels[:n]) - .10.
 # Plate positive 0.01m seat on actual cast continuous floor band, cable endpoint inside plate.
 for y,z,sign in [(yn,z0,1),(ys,z1,-1)]:box('Deep cable actual support plate',(xx,y-sign*.05,z),(.24,.12,.19),S,service,.005)
 for j,rr in enumerate((.009,.006,.013)):
  pts=[]
  for i in range(23):
   t=i/22;pts.append((xx+.04*j,(yn-.10)*(1-t)+(ys+.10)*t,z0*(1-t)+z1*t+.032*j-(.38+.12*j)*4*t*(1-t)))
  assert min(p[2]for p in pts)-rr>=2.1
  cable('Deep grounded mixed sag branch',pts,rr)
# Rooted original climbing vegetation only in protected sheltered niches, real leaf surfaces (no billboards).
def leaf(n,base,direction,length,width):
 p=Vector(base);v=Vector(direction).normalized();up=Vector((0,0,1));side=v.cross(up)
 if side.length<.01:side=v.cross(Vector((1,0,0)))
 side.normalize();center=p+v*length*.48;tip=p+v*length;norm=v.cross(side).normalized()*.001
 a=[p,center+side*width*.5,tip,center-side*width*.5,center+norm]
 verts=[tuple(t+norm)for t in a]+[tuple(t-norm)for t in a];ff=[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(9,6,5),(9,7,6),(9,8,7),(9,5,8),(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,5,0)]
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],ff);me.update();ob=bpy.data.objects.new(n,me);decor.objects.link(ob);me.materials.append(MOSS)
for x0,y0,sy,height in [(4.20,-.12,-1,1.75),(3.02,-5.54,+1,1.34),(15.0,.44,-1,1.52),(24.0,-4.03,+1,.92)]:
 for j in range(4):
  xx=x0+.025*j;pts=[]
  for k in range(14):
   t=k/13;pts.append((xx+.09*sin(t*8+j),y0+sy*(.035+.045*sin(t*5+j)),.045+t*height*(.73+.07*j)))
  cable('Rooted climbing stem at actual base',pts,.006 if j%2 else .0045,MOSS,decor)
  for k in range(2,len(pts),2):
   p=pts[k];sg=1 if (j+k)%3 else -1;leaf('Small authored pointed leaf',p,(sg*.9,sy*.4,.3),.105+.035*((j+k)%3),.048)
# Exact high offset bridge source. Re-check named actual E2 host base mesh bounds before emission.
BRDIR=R.parent/'floorfall_cloud_r12_offset_service_bridge';BRSRC=BRDIR/'service_bridge.py';BRPROOF=BRDIR/'SOURCE_PREFLIGHT.json'
assert filehash(BRSRC)=='abd751c357e00d50b768dfded3b61a5608168d613f17b29776714d5c31c1dab0' and filehash(BRPROOF)=='763d9983139982c9d9451eae7b69080c9a7a6c7f591ec4db159ed994d08b7c35'
brspec=importlib.util.spec_from_file_location('verified_offset_service_bridge',BRSRC);BR=importlib.util.module_from_spec(brspec);brspec.loader.exec_module(BR)
brproof=json.loads(BRPROOF.read_text());assert brproof['state']=='SOURCE_CLEAR_FOR_EXPLORATORY_NOT_NATIVE_NOT_ART'
assert all((n,li)not in MID_PROFILE_SELECTION for n,li in (('Depth1North',2),('Depth1South',2)))
old_boxes,_=BR.host_source();host_names=set(q['host']for q in brproof['host_positive_intentional_contacts']);base_hosts={}
s.view_layers[0].update()
for host in sorted(host_names):
 matches=[q for q in old_boxes if q['n']==host];assert len(matches)==1,host;expected=matches[0]
 ob=s.objects.get(host);assert ob and ob.type=='MESH' and len(ob.data.vertices)==8
 v=[tuple(ob.matrix_world@p.co)for p in ob.data.vertices];lo=[min(p[i]for p in v)for i in range(3)];hi=[max(p[i]for p in v)for i in range(3)]
 assert max(abs(lo[i]-expected['lo'][i])for i in range(3))<2e-5 and max(abs(hi[i]-expected['hi'][i])for i in range(3))<2e-5,(host,lo,hi)
 base_hosts[host]=BR.axis_box(host,[(lo[i]+hi[i])/2 for i in range(3)],[hi[i]-lo[i]for i in range(3)],'host')
bridge_objs=BR.emit(bpy,s,{'S':S,'SS':SS,'P':P,'RUST':RUST},service);assert len(bridge_objs)==52 and sum(len(o.data.polygons)*2 for o in bridge_objs)==624
actual_bridge={q['n']:q for q in BR.assembly()};s.view_layers[0].update()
for ob in bridge_objs:
 q=actual_bridge[ob.name];v=[tuple(ob.matrix_world@p.co)for p in ob.data.vertices];assert len(v)==8 and max(abs(v[j][i]-q['v'][j,i])for j in range(8)for i in range(3))<2e-5
actual_contacts=[]
for c in brproof['host_positive_intentional_contacts']:
 amount=BR.overlap(actual_bridge[c['bridge']],base_hosts[c['host']]);assert amount is not None and amount>1e-4 and abs(amount-c['minimum_positive_SAT_projection_m'])<3e-5,(c,amount);actual_contacts.append({'bridge':c['bridge'],'host':c['host'],'positive_base_SAT_projection_m':amount})
write_json('BRIDGE_BINDING_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_BRIDGE_BASE_HOST_BINDING_NOT_NATIVE_NOT_ART','source_sha256':filehash(BRSRC),'source_proof_sha256':filehash(BRPROOF),'actual_meshes':52,'actual_triangles':624,'actual_named_host_base_bounds_exact':len(base_hosts),'actual_base_contact_pairs':actual_contacts,'actual_min_underside_m':min(min(v[2]for v in q['v'])for q in actual_bridge.values()),'scope':'Exact rigid base mesh and identified host bounds/SAT; source sweep against prior bank and profile proofs. No full scene evaluated bevel collision, gameplay access or structural engineering claim.'})
write_json('APERTURE_PROFILE_BINDING_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_APERTURE_PROFILE_SOURCE_BINDING_NOT_NATIVE_NOT_ART','source_sha256':filehash(PFSRC),'source_proof_sha256':filehash(PFPROOF),'actual_selected_apertures':PROFILE_ROWS,'actual_profile_count':len(PROFILE_ROWS),'actual_profile_mesh_count':sum(q['actual_source_parts'] for q in PROFILE_ROWS),'old_ground_door_routes_preserved':True,'bridge_L2_anchors_unchanged':True,'scope':'Actual emitted source boxes with checked metric source profiles; no optical transparency, evaluated bevel or gameplay access claim.'})
stage('actual_selected_apertures_and_bridge_source_host_binding')
# Small physically grounded refuse at two sheltered right/remote thresholds, not in the protected road.
for x0,y0 in [(4.59,-5.48),(16.82,.34),(25.55,1.54)]:
 for i in range(3):
  yy=y0-.035*(i%2);xx=x0+.09*i;box('Grounded tiny folded scrap',(xx,yy,.057),(.077,.065,.024),GROUND,decor,.008)
 box('Weathered small packing carton',(x0+.18,y0,.12),(.28,.17,.16),RUST,decor,.010)
# Additional two visible owned pale practicals at measured real solid piers, never ambient fill.
def owned_pale(label,center,normal,energy,target):
 x,y,z=center;sy=normal
 box(label+' grounded steel housing',(x,y+sy*.07,z),(.22,.18,.22),S,service,.017)
 box(label+' visible pale lens',(x,y+sy*.172,z),(.13,.028,.128),LAMP,service,.009)
 d=bpy.data.lights.new(label+' owned area source','AREA');d.energy=energy;d.color=(1,.79,.51);d.shape='RECTANGLE';d.size=.135;d.size_y=.128
 o=bpy.data.objects.new(d.name,d);lighting.objects.link(o);o.location=(x,y+sy*.20,z);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
owned_pale('Right actual threshold practical',(4.35,-5.60,2.05),+1,14,(3.62,-5.00,1.38)) # solid pier x4.24..4.8; directional spill into right doorway/threshold
owned_pale('Middle receding shop practical',(14.29,.45,2.22),-1,16,(14.80,-.10,1.50)) # solid pier x14.1..14.42
# Mid depth and right retail signs: real perpendicular blades, physically attached on measured structural pier.
def commercial_blade(label,x,y,z,sy,w=.58,h=.84):
 for zz in (z-h*.31,z+h*.31):
  box(label+' actual wall seat plate',(x,y+sy*.018,zz),(.24,.07,.13),S,service,.007)
  box(label+' support projecting bracket',(x,y+sy*.22,zz),(.075,.47,.075),SS,service,.005)
 box(label+' actual pressed blade frame',(x,y+sy*(w/2+.11),z),(.075,w,h),RUST,detail,.014)
 box(label+' faded inset sign face',(x-.043,y+sy*(w/2+.11),z),(.021,w-.09,h-.12),P,detail,.004)
 for off,ww,hh in ((.22,.26,.035),(.0,.19,.038),(-.22,.28,.035)):
  box(label+' recovered glyph stem',(x-.058,y+sy*(w/2+.11),z+off),(.009,ww,hh),PAPER,detail,.001)
  box(label+' recovered glyph notch',(x-.058,y+sy*(w/2+.05),z+off+.055),(.009,.032,.14),PAPER,detail,.001)
commercial_blade('Right door salvaged blade',4.43,-5.60,2.69,+1,.50,.73)
commercial_blade('Middle shop blade sign',14.29,.45,3.06,-1,.58,.88) # actual lowest blade2.62m, clear of owned lamp2.22m and walking route
# Wall-rooted utility/drop cable at one varied right building pier. No payload on walking surface.
for xx in (4.92,5.03):
 cyl('Right vertical grounded service drop',(xx,-5.54,.28),(xx,-5.54,2.72),.019,S,service,12)
 for zz in (.44,1.36,2.43):box('Right service drop real saddle',(xx,-5.575,zz),(.12,.075,.065),SS,service,.004)
box('Right independent meter cover',(5.02,-5.49,1.55),(.26,.22,.38),P,service,.010)
# Exact one measured, unrotated CC0 ivy source cluster. A physical damp soil/root niche is attached to the actual L1 pier.
# All five actual embedded root centers were verified in that pier (x2.02..2.81,y0..0.36,z3.36..6.34).
# Source triangle projected distances to old cables failed; explicit reroute above gives >.0826m to nearest upper axis (radius .025m).
ivy_dir=R.parent/'floorfall_cloud_r12_ivy_cluster';ivy_manifest_path=ivy_dir/'R3_MANIFEST.json'
def source_h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert source_h(ivy_manifest_path)=='1a7d50e0e57c2fe4ab1688dc0c9bcb76aa13298cfccf6e98714dcd80f62ef515'
ivy_manifest=json.loads(ivy_manifest_path.read_text());assert ivy_manifest['state']=='SOURCE_ONLY_NOT_NATIVE_NOT_ART'
for fn,row in ivy_manifest['new_files'].items():
 q=ivy_dir/fn;assert q.is_file() and not q.is_symlink() and source_h(q)==row['sha256'] and q.stat().st_size==row['bytes']
root=(2.18,0.,5.82)
box('Ivy real cast cradle seated back',(2.18,-.019,5.813),(.13,.064,.075),C2,detail,.005)
box('Ivy cradle real bottom',(2.18,-.075,5.773),(.16,.10,.025),C2,detail,.005)
for xx in (2.108,2.252):box('Ivy real fractured niche side',(xx,-.075,5.808),(.016,.10,.07),C2,detail,.003)
box('Ivy real low retaining edge',(2.18,-.125,5.795),(.16,.015,.043),C2,detail,.003)
box('Ivy damp rooted soil pocket',(2.18,-.047,5.808),(.129,.09,.045),D,detail,.002)
# Import only exact pinned source adapter and preserve source geometry/UVs and alpha role.
import importlib.util
ivspec=importlib.util.spec_from_file_location('floorfall_ivy_r3_adapter',ivy_dir/'build_blender_r3.py');ivad=importlib.util.module_from_spec(ivspec);ivspec.loader.exec_module(ivad)
ivy_col=ivad.create_collection('parapet_hanging_drape',translation=root,rotate_wall_180=False)
assert len(ivy_col.objects)==61 and sum(len(o.data.polygons)for o in ivy_col.objects)==2652
# Right mid-pier measured root x7.16,y−5.6,z5.65. Rigid rotation of exact proven source. Existing gallery ladder fronts are >.50m from wall.
rroot=(7.16,-5.60,5.65)
def reflected_niche(label,local_c,dim,mat):
 x,y,z=local_c;return box(label,(rroot[0]-x,rroot[1]-y,rroot[2]+z),dim,mat,detail,.003)
reflected_niche('Right ivy real cradle back',(0,-.019,-.007),(.13,.064,.075),C2)
reflected_niche('Right ivy real cradle bottom',(0,-.075,-.047),(.16,.10,.025),C2)
for x in (-.072,.072):reflected_niche('Right ivy fractured cradle side',(x,-.075,-.012),(.016,.10,.07),C2)
reflected_niche('Right ivy low cradle retaining edge',(0,-.125,-.025),(.16,.015,.043),C2)
reflected_niche('Right ivy damp rooted soil pocket',(0,-.047,-.012),(.129,.09,.045),D)
ivy_right=ivad.create_collection('parapet_hanging_drape',translation=rroot,rotate_wall_180=True)
# Upper balcony anchored planter/climber, x2.42 inside L2 actual cast pier x2.19..2.72. Source clip required removing one coincident old vertical seam only.
uroot=(2.42,0.,6.86)
box('Upper planter actual base seated on landing',(2.42,-.075,6.8035),(.24,.17,.077),C2,detail,.004)
box('Upper planter actual back',(2.42,-.022,6.853),(.22,.049,.102),C2,detail,.004)
box('Upper planter actual front wall',(2.42,-.151,6.85),(.22,.024,.096),C2,detail,.003)
for xx in (2.315,2.525):box('Upper planter cast side',(xx,-.075,6.85),(.027,.14,.096),C2,detail,.003)
box('Upper planter actually seated damp soil',(2.42,-.047,6.861),(.129,.09,.045),D,detail,.002)
ivy_upper=ivad.create_collection('base_crack_climber',translation=uroot,rotate_wall_180=False)
ivy_cols=(ivy_col,ivy_right,ivy_upper)
assert all(len(c.objects)==61 and sum(len(o.data.polygons)for o in c.objects)==2652 for c in ivy_cols)
ivy_mats=sorted({o.data.materials[0]for c in ivy_cols for o in c.objects if o.data.materials[0].name.startswith('R12_IVY_EXACT_CC0_LEAF_SEPARATE_OPACITY')},key=lambda m:m.name);assert len(ivy_mats)==3
ivy_mat=ivy_mats[0];ivn=ivy_mat.node_tree.nodes
assert not ivy_mat.use_backface_culling and any(a.type=='MATH' and a.operation=='GREATER_THAN' and abs(a.inputs[1].default_value-127.5/255)<1e-6 for a in ivn)
ivy_raw=json.loads((ivy_dir/'PURE_SOURCE_IVY_R3_RECEIPT.json').read_text());ivy_actual_roles={}
for role,row in ivy_raw['exact_material_dependencies'].items():
 tx=ivn['Exact source '+role];im=tx.image;q=Path(bpy.path.abspath(im.filepath));assert im.source=='FILE' and list(im.size)==[2048,2048] and source_h(q)==row['sha256'] and q.stat().st_size==row['bytes']
 assert im.colorspace_settings.name==('sRGB' if role=='Color'else'Non-Color');ivy_actual_roles[role]={'relative_source_path':'../'+ivy_dir.name+'/bound_atlas_original/'+q.name,'sha256':row['sha256'],'bytes':row['bytes'],'decoded_RNA_dimensions':list(im.size),'colorspace':im.colorspace_settings.name}
# Same exact four original images in all three materials; direct role/path readback on each instance, independent alpha shader gate.
for mm in ivy_mats:
 nn=mm.node_tree.nodes;assert not mm.use_backface_culling and any(a.type=='MATH' and a.operation=='GREATER_THAN' and abs(a.inputs[1].default_value-127.5/255)<1e-6 for a in nn)
 for role,row in ivy_raw['exact_material_dependencies'].items():
  im=nn['Exact source '+role].image;q=Path(bpy.path.abspath(im.filepath));assert list(im.size)==[2048,2048] and source_h(q)==row['sha256'] and im.colorspace_settings.name==('sRGB' if role=='Color'else'Non-Color')
ivy_leaf_objs=[o for c in ivy_cols for o in c.objects if o.data.materials[0] in ivy_mats];assert len(ivy_leaf_objs)==72;ivtan_error=0.;ivtan_min=1.
for o in ivy_leaf_objs:
 me=o.data;assert me.uv_layers.get('Ivy_Atlas_UV') is not None;me.calc_tangents(uvmap='Ivy_Atlas_UV')
 for lp in me.loops:
  tangent=lp.tangent;normal=me.corner_normals[lp.index].vector;uvbit=lp.bitangent
  assert all(math.isfinite(v)for v in (*tangent,*normal,*uvbit));ivtan_error=max(ivtan_error,abs(normal.dot(tangent)),abs(normal.dot(uvbit)));ivtan_min=min(ivtan_min,tangent.length,uvbit.length)
 me.free_tangents()
assert ivtan_min>.999 and ivtan_error<1e-5
write_json('IVY_BINDING_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_SOURCE_IVY_BINDING_NOT_NATIVE_NOT_ART','source_manifest_sha256':source_h(ivy_manifest_path),'root_world_m':root,'additional_roots_world_m':[rroot,uroot],'actual_collections':3,'actual_objects':sum(len(c.objects)for c in ivy_cols),'actual_triangles':7956,'actual_leaf_objects':len(ivy_leaf_objs),'exact_original_source_roles':ivy_actual_roles,'opacity_rule':'separate original linear grayscale >127.5/255; transparent/Principled mix, two-sided','actual_base_leaf_tangent_min_length':ivtan_min,'actual_base_leaf_tangent_orthogonality_error':ivtan_error,'source_yz_habitat':'measured L1 cast pier; real soil pocket and failure-weather niche; high drape above route','upper_power_wire_repair':'actual x2.64/2.70/2.76 m at y-.09; source triangle distance nearest .08261 m >0.025 radius; clamps x2.60..2.80 above existing cast pier','scope':'source-level cable triangle projection and cast contact only; no full scene collision or visibility/alpha art claim until image.'})
# Standalone R5 dense foliage actual source result is pending a separately measured current left-pier cut/host adapter.
# This candidate deliberately retains the three previously measured E1E R3 clusters; no guessed extra plant or copied source geometry.
write_json('R5_IVY_CONTEXT_HOLD.json',{'state':'NEW_R5_CONTEXT_PLACEMENT_HOLD_NO_NEW_MESH','existing_E1E_exact_ivy_clusters_retained':3,'new_dense_R5_contextual_host_adapter_pending':True,'scope':'No new R5 integration until measured cast soil cut/root/utility/route and actual source gates.'})
# Physical bounded cool-gray street atmosphere, no opaque surface, no emission. Density fades in along X after foreground.
haze=bpy.data.materials.new('Deep street sparse cool particulate air');haze.use_nodes=True;hn=haze.node_tree.nodes;hl=haze.node_tree.links
for node in list(hn):hn.remove(node)
hout=hn.new('ShaderNodeOutputMaterial');vsc=hn.new('ShaderNodeVolumeScatter');vsc.inputs['Color'].default_value=(.57,.66,.63,1);vsc.inputs['Anisotropy'].default_value=.16
htc=hn.new('ShaderNodeTexCoord');hsep=hn.new('ShaderNodeSeparateXYZ');hl.new(htc.outputs['Generated'],hsep.inputs[0]);hr=hn.new('ShaderNodeMapRange');hr.clamp=True;hr.inputs['From Min'].default_value=0.;hr.inputs['From Max'].default_value=.19;hr.inputs['To Min'].default_value=0.;hr.inputs['To Max'].default_value=.014;hl.new(hsep.outputs['X'],hr.inputs['Value']);hl.new(hr.outputs['Result'],vsc.inputs['Density']);hl.new(vsc.outputs['Volume'],hout.inputs['Volume'])
bounds('Physical deep street air volume',8.0,70.5,-13,17,-.049,25.0,haze,context,0.)
# Continuous site bearing unchanged except extension under genuinely modeled farther street. No fake opaque background or hidden sources.
# The site bearing surface is exactly seated at the new road and foundation underside.
# Disjoint local footings connect the retained nearby building slabs to that grade.
site_bearing_z=-.25
footing_defs=[('Main continuous primary bearing',-4.4,4.4,0,3.12,-.16),('North west retained bank bearing',-9,-4.4,0,2.8,0),('North east retained bank bearing',4.4,8.0,0,2.8,0),('South west retained bank bearing',-9,-4.2,-8.1,-5.6,0),('South middle retained bank bearing',-4.2,.7,-8.1,-5.6,0),('South shop bearing left of doorway',.7,3.08,-8.1,-5.6,0),('South shop bearing behind existing entry slab',3.08,4.24,-8.1,-5.94,0),('South shop bearing right of doorway',4.24,4.8,-8.1,-5.6,0),('South east retained bank bearing',4.8,9.4,-8.1,-5.6,0)]
for i,(label,a,b,c,d,top) in enumerate(footing_defs):
 assert top>site_bearing_z
 for _,l,h,y0,y1,_ in footing_defs[i+1:]:assert min(b,h)-max(a,l)<=1e-9 or min(d,y1)-max(c,y0)<=1e-9
 # Existing sidewalks/curbs are to the outside of these footprints; the right doorway
 # already has a full-depth entry slab, so this footing excludes its exact rectangle.
 assert not(a<4.24 and b>3.08 and c<-5.6 and d>-5.94)
 bounds(label,a,b,c,d,site_bearing_z,top,C2,context,0.)
bounds('Continuous exploratory site bearing',-25,71,-25,25,-.42,site_bearing_z,AS,context,0.)
# light: broad neutral overcast world and one actual sun, no fill points.
world=bpy.data.worlds.new('Neutral overcast sky');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.54,.64,.67,1);world.node_tree.nodes.get('Background').inputs[1].default_value=1.25;s.world=world
sun=bpy.data.lights.new('Visible-sky sun','SUN');sun.energy=2.0;sun.angle=math.radians(38);ob=bpy.data.objects.new(sun.name,sun);lighting.objects.link(ob);ob.rotation_euler=Vector((.21,-.61,.76)).to_track_quat('Z','Y').to_euler()
# cameras: player-height alley diagonal, then frontal documentary for the modular bay.
def cam(name,loc,target,lens):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=150;return o
street=cam('Street eye',(-6.85,-3.30,1.67),(2.38,-.20,3.09),27)
hero=cam('Facade documentary',(-5.25,-4.45,2.45),(.42,.10,4.68),29)
roofcam=cam('Actual rooftop macro silhouette',(-30.,-48.,44.),(14.,-1.,8.),28)
macrocam=cam('Actual secondary court full macro',(-38.,-60.,50.),(18.,-5.,8.),28)
s.camera=street;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=False;s.cycles.max_bounces=8;s.cycles.diffuse_bounces=4
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.threads_mode='FIXED';s.render.threads=4
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.58
# Scoped source road top XY proof from exact modeled rectangle parameters; basin inner patch separate.
roads=[(a,b,c,d)for _,a,b,c,d in road_defs]
for i,(a,b,c,d) in enumerate(roads):
 for l,h,y0,y1 in roads[i+1:]:assert min(b,h)-max(a,l)<=1e-9 or min(d,y1)-max(c,y0)<=1e-9
# Exact official 2K CC0 originals, streamed from the sibling private cloud source set.
# No upscale, no provider-MD5 assertion, no true1K derivation claimed. All seven exact file hashes verified.
SCANROOT=R.parent/'floorfall_cloud_cc0_r12'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
manifest_path=SCANROOT/'SOURCE_MANIFEST.json';assert sha(manifest_path)=='b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6'
scan_manifest=json.loads(manifest_path.read_text());assert scan_manifest['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART'
scan_roles={}
ROAD_SCANROOT=R.parent/'floorfall_cloud_cc0_road_r12';road_manifest_path=ROAD_SCANROOT/'SOURCE_MANIFEST.json';assert sha(road_manifest_path)=='0c71fc43952cffc1dc9e07491c768b33efcee02602c9717d9f3157f640cc0635';road_manifest=json.loads(road_manifest_path.read_text());assert road_manifest['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART'
PLAIN_SCANROOT=R.parent/'floorfall_cloud_cc0_plaincast_r12';plain_manifest_path=PLAIN_SCANROOT/'SOURCE_MANIFEST.json';assert sha(plain_manifest_path)=='76cdc12188b7053ea0d6a25f7b74783e91fbec9ccfaaadbc06a2a506fa9b443a';plain_manifest=json.loads(plain_manifest_path.read_text());assert plain_manifest['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART'
def scanmat(asset,label,physical_width,normal_strength,source_root=SCANROOT,source_manifest=scan_manifest):
 cfg=source_manifest['sets'][asset];assert cfg['license']=='CC0 1.0' and cfg['published_width_m']==physical_width
 m=bpy.data.materials.new(label);m.use_nodes=True;nt=m.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF');uv=n.new('ShaderNodeUVMap');uv.uv_map='ScanMetricPBR'
 nodes={};out={}
 for role,d in cfg['actual_2k_role_files'].items():
  f=source_root/asset/d['file'];assert f.is_file() and d['sha256']==sha(f) and d['bytes']==f.stat().st_size and d['dimensions']==[2048,2048]
  im=bpy.data.images.load(str(f),check_existing=True);im.colorspace_settings.name='sRGB' if role=='diff' else 'Non-Color'
  assert im.source=='FILE' and im.packed_file is None and list(im.size)==[2048,2048] and im.colorspace_settings.name==('sRGB' if role=='diff' else 'Non-Color')
  tx=n.new('ShaderNodeTexImage');tx.image=im;tx.extension='REPEAT';tx.projection='FLAT';tx.interpolation='Linear';l.new(uv.outputs['UV'],tx.inputs['Vector']);nodes[role]=tx
  out[role]={'source_path':'../'+source_root.name+'/'+asset+'/'+d['file'],'sha256':d['sha256'],'bytes':d['bytes'],'actual_RNA_dimensions':list(im.size),'actual_colorspace':im.colorspace_settings.name,'source_bit_depth':d['bit_depth']}
 l.new(nodes['diff'].outputs['Color'],bs.inputs['Base Color']);l.new(nodes['rough'].outputs['Color'],bs.inputs['Roughness'])
 norm=n.new('ShaderNodeNormalMap');norm.space='TANGENT';norm.uv_map='ScanMetricPBR';norm.inputs['Strength'].default_value=normal_strength;l.new(nodes['nor_gl'].outputs['Color'],norm.inputs['Color']);l.new(norm.outputs['Normal'],bs.inputs['Normal'])
 if 'metal' in nodes:l.new(nodes['metal'].outputs['Color'],bs.inputs['Metallic'])
 else:bs.inputs['Metallic'].default_value=0.
 scan_roles[label]={'source_asset':asset,'license':cfg['license'],'official_page':cfg['official_asset_page'],'physical_U_repeat_width_m':physical_width,'V_repeat_m_assumed_square_source':physical_width,'actual_normal_space':'TANGENT','normal_strength':normal_strength,'actual_file_roles':out,'metallic_rule':'source metal map'if 'metal'in nodes else'explicit dielectric zero'}
 return m
SMOOTHROOT=R.parent/'floorfall_cloud_cc0_smoothcast_r12';smooth_path=SMOOTHROOT/'SOURCE_MANIFEST.json';assert sha(smooth_path)=='8e08c54f495535017740f07f7c42fab52e2013dda409e6d1bd8d4d39d01d1dd4';smooth_manifest=json.loads(smooth_path.read_text());assert smooth_manifest['state']=='ACTUAL_OFFICIAL_CC0_SOURCE_DOWNLOADS_NOT_NATIVE_NOT_ART'
SC=scanmat('concrete_slab_wall_02','CC0 FormSlab02 actual 2K',2.1,.65);SM=scanmat('rusty_metal_04','CC0 RustPaint04 actual 2K',2.0,.75);SA=scanmat('asphalt_04','CC0 DryAsphalt04 actual 2K',4.0,.72,ROAD_SCANROOT,road_manifest);CR=scanmat('rough_concrete','CC0 BareCastRough actual 2K',1.2,.61,PLAIN_SCANROOT,plain_manifest);FC=scanmat('scuffed_cement','CC0 FineScuffed cast substrate proxy actual 2K',1.6,1.,SMOOTHROOT,smooth_manifest)
# Same actual F hue and linear neutral substrate calibration; no oval repair overlay or artificial bright halo.
fn=FC.node_tree.nodes;fl=FC.node_tree.links;fb=fn.get('Principled BSDF');ft=fb.inputs['Base Color'].links[0].from_node;fl.remove(fb.inputs['Base Color'].links[0]);hs=fn.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.45;hs.inputs['Value'].default_value=1.;fl.new(ft.outputs['Color'],hs.inputs['Color']);mul=fn.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;mul.inputs[2].default_value=(.88,.94,1.,1.);fl.new(hs.outputs['Color'],mul.inputs[1]);fl.new(mul.outputs[0],fb.inputs['Base Color']);scan_roles[FC.name]['source_use']='original worn floor photograph, selective fine cast substrate proxy; not measured wall';scan_roles[FC.name]['linear_color_tint']=[.88,.94,1.];scan_roles[FC.name]['saturation']=.45
# Prior G actual source photometric comparison calibrated only local rough mineral branch; apply same linear color at two physically partitioned local insert faces.
assert filehash(R.parent/'floorfall_cloud_r12_material_G'/'ACTUAL_G_RECEIPT.json')=='4cee1375effd2992b2ae25f350843b1309a69085f4910feb6dcbc8250779dd2d'
cn=CR.node_tree.nodes;cl=CR.node_tree.links;cb=cn.get('Principled BSDF');ct=cb.inputs['Base Color'].links[0].from_node;cl.remove(cb.inputs['Base Color'].links[0]);ch=cn.new('ShaderNodeHueSaturation');ch.inputs['Saturation'].default_value=.66;ch.inputs['Value'].default_value=1.;cl.new(ct.outputs['Color'],ch.inputs['Color']);cm=cn.new('ShaderNodeMixRGB');cm.blend_type='MULTIPLY';cm.inputs[0].default_value=1.;cm.inputs[2].default_value=(.61*.58,.64*.535,.67*.565,1.);cl.new(ch.outputs['Color'],cm.inputs[1]);cl.new(cm.outputs[0],cb.inputs['Base Color']);scan_roles[CR.name]['local_linear_G_repair_tint']=[.58,.535,.565];scan_roles[CR.name]['prior_E_linear_tint']=[.61,.64,.67];scan_roles[CR.name]['prior_E_saturation']=.66;scan_roles[CR.name]['combined_linear_tint']=[.61*.58,.64*.535,.67*.565];scan_roles[CR.name]['source_use']='only physically bounded replacement mineral inserts, no broad rough.'
# Real local world-position weather mask. Actual named clamp/cabinet/bracket geometry governs compact drip origins.
# No ambient painted shadow, no broad roughcast or emission. Every field mathematically zero outside explicit support.
wh=FC.node_tree.nodes;wl=FC.node_tree.links
geo=wh.new('ShaderNodeTexCoord');geo.object=texture_anchor;sep=wh.new('ShaderNodeSeparateXYZ');wl.new(geo.outputs['Object'],sep.inputs[0]);noise=wh.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=23.;noise.inputs['Detail'].default_value=3.;wl.new(geo.outputs['Object'],noise.inputs['Vector'])
def scalar_math(op,a,b=None):
 nod=wh.new('ShaderNodeMath');nod.operation=op
 for i,v in enumerate((a,b)):
  if v is None:continue
  if isinstance(v,(int,float)):nod.inputs[i].default_value=v
  else:wl.new(v,nod.inputs[i])
 return nod.outputs[0]
def compact_axis(socket,loc,r):
 d=scalar_math('ABSOLUTE',scalar_math('SUBTRACT',socket,loc));d=scalar_math('DIVIDE',d,r);return scalar_math('MAXIMUM',scalar_math('SUBTRACT',1.,d),0.)
# Origin x,y,z top; width/radius x; narrow support around actual face Y; gradual gravity length.
weather_rows=[('primary real downpipe clamp below',4.24,0.,4.82,.18,.033,.94),('upper real downpipe clamp below',4.24,0.,6.52,.16,.033,.88),('primary actual electrical enclosure underside',2.40,0.,1.18,.24,.033,.70),('middle north actual mounted AC support',14.28,.45,4.13,.17,.033,.76),('right actual gallery bracket runoff',7.10,-5.60,2.30,.19,.033,.77)]
# Actual geometry witness for each root: exact prior clamp/cabinet/bracket placement or actual cylinder endpoint bounds.
s.view_layers[0].update();weather_witness=[]
for label,x,y,z,w,yy,length in weather_rows:
 if 'downpipe' in label: target=next(o for o in s.objects if o.name.startswith('Drain clamp plate') and abs(o.location.x-x)<.001 and abs(o.location.z-z)<.001)
 elif 'electrical' in label:target=s.objects['Electrical switch enclosure'];assert abs(target.location.x-x)<.001 and abs(target.location.z-target.dimensions.z/2-z)<.01
 elif 'AC support' in label:target=next(o for o in s.objects if o.name.startswith('Depth1North_AC support') and abs(o.location.x-x)<.001 and abs(o.location.z-z)<.08)
 else:target=next(o for o in s.objects if o.name.startswith('Right gallery underside seated wall plate')and abs(o.location.x-x)<.001);assert abs(target.location.z-target.dimensions.z/2-z)<.03
 weather_witness.append({'label':label,'actual_scene_host':target.name,'actual_center_m':list(target.location),'compact_mask_source_bounds_m':[[x-w,y-yy,z-length],[x+w,y+yy,z]]})
scan_roles[FC.name]['actual_causal_geometry_witnesses']=weather_witness
mask=None
for label,x,y,z,w,yy,length in weather_rows:
 X=compact_axis(sep.outputs['X'],x,w);Y=compact_axis(sep.outputs['Y'],y,yy);Z=scalar_math('MAXIMUM',scalar_math('MINIMUM',scalar_math('DIVIDE',scalar_math('SUBTRACT',sep.outputs['Z'],z-length),length),1.),0.);Z=scalar_math('MULTIPLY',Z,scalar_math('LESS_THAN',sep.outputs['Z'],z));W=scalar_math('MULTIPLY',scalar_math('MULTIPLY',X,Y),Z);W=scalar_math('MULTIPLY',W,scalar_math('ADD',.45,scalar_math('MULTIPLY',.55,noise.outputs['Fac'])));mask=W if mask is None else scalar_math('MAXIMUM',mask,W)
# Raw normal unchanged; compact attenuation of fine source diffuse and modest localized damp roughness only.
weath_mix=wh.new('ShaderNodeMixRGB');weath_mix.blend_type='MULTIPLY';wl.new(mask,weath_mix.inputs[0]);wl.new(mul.outputs[0],weath_mix.inputs[1]);weath_mix.inputs[2].default_value=(.68,.75,.68,1.);wl.remove(fb.inputs['Base Color'].links[0]);wl.new(weath_mix.outputs[0],fb.inputs['Base Color'])
rawrough=fb.inputs['Roughness'].links[0].from_node;rough_scale=scalar_math('MULTIPLY',mask,.16);rough_out=scalar_math('MAXIMUM',scalar_math('SUBTRACT',rawrough.outputs['Color'],rough_scale),.42);wl.remove(fb.inputs['Roughness'].links[0]);wl.new(rough_out,fb.inputs['Roughness']);scan_roles[FC.name]['localized_causal_weather_fields']=weather_rows;scan_roles[FC.name]['localized_weather_scope']='world metric compact static runoff below actual clamp/cabinet/bracket. Dark diffuse and modest roughness only, no global attenuation, no emission, no raw map change.'
s.view_layers[0].update();scan_assignments={}
def bind_scan(o,m,period):
 # Physical UV in metres using outward face normal and right-handed tangent axes in world space.
 # Cast courses align world height across same pour. No per-panel random phase.
 me=o.data;assert not me.uv_layers and len(me.polygons)==6
 uv=me.uv_layers.new(name='ScanMetricPBR');uv.active_render=True
 local_expected={};me.update()
 for poly in me.polygons:
  N=(o.matrix_world.to_3x3()@poly.normal).normalized();ref=Vector((0,0,1))if abs(N.z)<.88 else Vector((0,1,0));T=ref.cross(N).normalized();B=N.cross(T).normalized()
  assert T.cross(B).dot(N)>.999999
  tl=(o.matrix_world.to_3x3().inverted()@T).normalized();bl=(o.matrix_world.to_3x3().inverted()@B).normalized()
  for k in poly.loop_indices:
   world=o.matrix_world@me.vertices[me.loops[k].vertex_index].co
   uv.data[k].uv=(world.dot(T)/period,world.dot(B)/period);local_expected[k]=(tl,bl)
 me.calc_tangents(uvmap=uv.name)
 min_dot=1.;errors=[]
 for lp in me.loops:
  t,b=local_expected[lp.index];min_dot=min(min_dot,lp.tangent.dot(t),lp.bitangent.dot(b))
  errors.append(abs(me.corner_normals[lp.index].vector.dot(lp.tangent)))
 assert min_dot>.999 and max(errors)<1e-5,(o.name,min_dot,max(errors))
 me.free_tangents()
 old=o.data.materials[0].name;o.data.materials[0]=m
 return {'previous_role':old,'new_role':m.name,'base_faces':len(me.polygons),'min_actual_UV_tangent_bitangent_expected_dot':min_dot,'max_actual_normal_tangent_abs_dot':max(errors),'physical_UV_repeat_m':period,'no_evaluated_bevel_or_export_tangent_claim':True}
for o in sorted(s.objects,key=lambda v:v.name):
 if o.type!='MESH' or len(o.data.materials)!=1:continue
 n=o.name;z=o.location.z
 # Concrete visible cast wall families only; original procedural repairs remain distinct.
 # Banded precast source only on a few genuine localized cast insert faces.
 concrete_target=(n.startswith(('G_shop_pier_0','G_shop_head_0','Depth1North_L0_pier0')) and o.data.materials[0] in (C,C2))
 # Seam-free bare cast on whole selected broad structural families; procedural age changes on neighboring buildings.
 plain_target=(n.startswith(('Right shop actual pier','Right shop cast head','L2_shifted_pier','Depth1South_','Depth2North_','OffsetNorth_','FarCourtSouth_','LongDepth3South_','LongDepth4NorthB_','LongDepth5South_')) and o.data.materials[0] in (C,C2) and any(k in n for k in ('pier','head','sill','backwall','sides','cast','loadbearing_plate')))
 # Selected corroded sheet runs and actual service access areas only.
 steel_target=(n in SKY_STEEL_NAMES or n in COURT_STEEL_NAMES or n=='Short lower repair plate after old sheet loss') or (n.startswith('G_shop_fold0_') and .20<z<.84) or n.startswith('G_shop_shutterHood0') or (n.startswith('Right industrial rolled shutter') and .20<z<.92) or n.startswith('Right cabinet rusted access strip') or n.startswith('Blade sign outer pressed frame')
 road_target=(o.data.materials[0]==AS and (n.startswith('Asphalt continuous ') or n in set(q[0]for q in road_defs[6:]) or n in COURT_ROAD_NAMES))
 # Fine broad faces selective, rough on a few actual worn cast pier families; no checkerboard phase noise.
 fine_target=plain_target or n in COURT_FINE_NAMES or n in SKY_FINE_NAMES or (n.startswith('Opposite real structural pier') and abs(o.location.x-7.1)<.012 and o.data.materials[0] in(C,C2)) or (n.startswith(('G_shop_pier_','G_shop_head_','L1_mixed_pier_','L1_mixed_head_','L1_mixed_endpier','L2_shifted_endpier','Depth1North_L1_pier0','Opposite lower wall','Opposite upper wall','Gallery door lower cast')) and o.data.materials[0] in(C,C2))
 repair_target=('Actual local rough cast repair' in n and o.data.materials[0] in(C,C2))
 if concrete_target:scan_assignments[n]=bind_scan(o,SC,2.1)
 elif repair_target:scan_assignments[n]=bind_scan(o,CR,1.2)
 elif fine_target:scan_assignments[n]=bind_scan(o,FC,1.6)
 elif steel_target:scan_assignments[n]=bind_scan(o,SM,2.0)
 elif road_target:scan_assignments[n]=bind_scan(o,SA,4.0)
assert len(scan_assignments)>15 and set(q['new_role']for q in scan_assignments.values())=={SC.name,SM.name,SA.name,CR.name,FC.name}
# Actual linked role readback at construction, no native/FBX claim.
for m in (SC,SM,SA,CR,FC):
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');nm=bs.inputs['Normal'].links[0].from_node
 assert nm.type=='NORMAL_MAP' and nm.space=='TANGENT' and nm.uv_map=='ScanMetricPBR'
 for field,role in [('Base Color','diff'),('Roughness','rough')]:
  tx=bs.inputs[field].links[0].from_node
  if m==FC and field=='Base Color':
   assert tx==weath_mix and tx.inputs[1].links[0].from_node==mul and mul.inputs[1].links[0].from_node==hs;tx=hs.inputs['Color'].links[0].from_node
  if m==FC and field=='Roughness':
   assert tx==rough_out.node and rawrough.type=='TEX_IMAGE';tx=rawrough
  if m==CR and field=='Base Color':
   assert tx==cm and tx.inputs[1].links[0].from_node==ch;assert abs(ch.inputs['Saturation'].default_value-.66)<1e-6;tx=ch.inputs['Color'].links[0].from_node
  assert tx.type=='TEX_IMAGE' and tx.image.colorspace_settings.name==('sRGB'if role=='diff'else'Non-Color')
 if m in (SC,SA,CR,FC):assert not bs.inputs['Metallic'].is_linked and bs.inputs['Metallic'].default_value==0.
 else:assert bs.inputs['Metallic'].links[0].from_node.type=='TEX_IMAGE'
write_json('SCAN_BINDING_RECEIPT.json',{'state':'ACTUAL_CLOUD_EXPLORATORY_SCAN_BINDINGS_NOT_NATIVE_NOT_ART','manifest_sha256':sha(manifest_path),'road_manifest_sha256':sha(road_manifest_path),'plain_manifest_sha256':sha(plain_manifest_path),'smooth_manifest_sha256':sha(smooth_path),'actual_roles':scan_roles,'actual_mesh_assignments':scan_assignments,'scope':'Actual raw source 2K base assignments at pre-replacement stage; old east road then removed exactly by separately validated wet binding. No derived 1K or production/native admission.'})
# Exact controlled R3 actual wet source helper, candidate-local integral replacement AFTER original dry east scan is checked.
wetdir=R.parent/'floorfall_cloud_r12_wet_street_E2_adapter_R1B';wetsrc=wetdir/'wet_street_E2_adapter.py';wetproof=wetdir/'SOURCE_RECEIPT.json'
assert filehash(wetsrc)=='5a12603d2aa225bcb89b7ef745722f6dd1224915430eba3865010474c918a596' and filehash(wetproof)=='e4fb67fdb21fe7c8b3d881170f37d0495a8da5f19aaa9e19be87cfcb53b98732'
wsp=importlib.util.spec_from_file_location('verified_wet_street_patch',wetsrc);wm=importlib.util.module_from_spec(wsp);wsp.loader.exec_module(wm)
wetcontrols=wm.build_replacement(s,decor);wm.set_condition(wetcontrols,'water');wetoptics=wm.verify_actual_optical_path(s,wetcontrols)
assert s.objects.get('Asphalt continuous east')is None
write_json('WET_BINDING_RECEIPT.json',{'state':'ACTUAL_EXPLORATORY_E2_WIDE_PHYSICAL_WET_ROAD_BINDING_NOT_NATIVE_NOT_ART','source_sha256':filehash(wetsrc),'source_receipt_sha256':filehash(wetproof),'actual_replacement_road':wetcontrols['road'].name,'actual_closed_water':wetcontrols['water'].name,'actual_metric_tangent_min':wetcontrols['actual_metric_tangent_min'],'actual_wide_spatial_point_weights_verified':wetcontrols['actual_wide_spatial_point_weights_verified'],'actual_evaluated_optical_path':wetoptics,'initial_actual_condition':'water','planned_fixed_render_controls':['water','dry','damp'],'old_east_road_removed_exact_once':True,'scope':'Actual current scene path, original scan role and optical material validated before render. Integrated fixed dry/damp/water controls required subsequently; no art/game claim in this pre-render receipt.'})
stage('ivy_haze_camera_actual_scans_and_integral_wet_binding')
# Save before image generation. No production FBX/UV claims.
s.render.filepath=str(R/'street_eye.png');assert not any(os.path.lexists(R/n)for n in (BLEND,BLEND+'1',BLEND+'2',BLEND+'@'))
bpy.ops.wm.save_as_mainfile(filepath=str(R/BLEND));assert stat.S_ISREG(os.lstat(R/BLEND).st_mode) and (R/BLEND).stat().st_size>1024 and not any(os.path.lexists(R/n)for n in (BLEND+'1',BLEND+'2',BLEND+'@'))
count=sum(len(o.data.polygons) for o in s.objects if o.type=='MESH')
receipt={'state':'EXPLORATORY_AUTHORED_CLOUD_STUDY_NOT_NATIVE_NOT_AAA','blender':bpy.app.version_string,'units':'metres','main_frontage_width_m':8.8,'main_frontage_height_m':12.33,'street_clear_lane_y_m':[-4.77,-.97],'original_procedural_materials':True,'external_assets_only_exact_verified_CC0_scan_materials':True,'source_scan_manifest_sha256':'b0bbb7aa55e51d455563c5d00f21324fee4346cda58381ec17aadb18837889f6','road_source_manifest_sha256':'0c71fc43952cffc1dc9e07491c768b33efcee02602c9717d9f3157f640cc0635','plain_source_manifest_sha256':'76cdc12188b7053ea0d6a25f7b74783e91fbec9ccfaaadbc06a2a506fa9b443a','dry_asphalt_source_and_actual_E2_wider_shallow_wet_insert':True,'mesh_objects':sum(o.type=='MESH' for o in s.objects),'mesh_base_polygons':count,'curve_objects':sum(o.type=='CURVE' for o in s.objects),'practical_lights':3,'sky_sun':1,'camera_eye_m':list(street.location),'camera_focal_mm':street.data.lens,'no_runtime_UV_export_or_game_ready_claim':True,'actual_2K_original_scan_binding_receipt':True,'actual_preliminary_recessed_water_geometry':True,'camera_A_unchanged':True,'far_T_real_transverse_ground':True,'transverse_clear_width_m':3.1,'source_road_rectangles_no_positive_xy_overlap':True,'source_continuation_clear_lane_m':3.8,'source_long_alley_road_length_m':65-11,'water_interface_clearance_m':.0002,'base_A_sha256':'b211e08a4d3f5d914009d591eb7ff3f04d198da3c35978332020a6c125c3e725','base_B_sha256':'b3dba320f00c7ddb25cd6b7920ae1bc0ec2e42698fee6534cef3868ba9f18d9e','base_CC_sha256':'5a1a3e619cefa933006baa333e66cb3d43a698aaf1a982e1ee6a3667e7aa2337','actual_offsets_three_receding_banks':True,'continuous_site_bearing_top_m':site_bearing_z,'local_disjoint_footing_rectangles':footing_defs,'site_scope':'Retained and new slab bearing geometry; not full foundation engineering or complete collision proof.','D3_actual_png_sha256':'d85dd087377cf7ef175d7027d3aad6feec2ba8fc78078f5be2a0c717c752a3e3','actual_added_deep_atmosphere_density_max_per_m':.014,'atmosphere_scatter_no_emission':True,'far_finite_route_disclosed':True,'owned_practical_pale_additions':2,'actual_exact_CC0_ivy_source_cluster':True,'ivy_scope':'three measured rooted clusters, separate actual opacity; scoped host and selected obstruction checks, no comprehensive scene collision.','D4E_actual_png_sha256':'10866ddff19f5ec3a9c01526f03cfcc062bdb8106d76756f9cf328899e30c5fa','direct_cylinder_actual_helper_sha256':filehash(CYLSRC),'direct_cylinder_actual_benchmark_sha256':filehash(CYLPROOF),'direct_cylinder_object_count':CYLCOUNT,'direct_cylinder_actual_template_observations':CF.observations,'roof_camera_eye_m':list(roofcam.location),'roof_camera_focal_mm':roofcam.data.lens,'roof_camera_scope':'fixed original E1 roof camera unchanged; new secondary court may crop at lower edge','supplemental_macro_camera_eye_m':list(macrocam.location),'supplemental_macro_camera_focal_mm':macrocam.data.lens,'supplemental_macro_scope':'actual entire finite architecture study with selected source projection fit, not a city','smooth_cast_source_manifest_sha256':sha(smooth_path),'fine_cast_source_is_floor_proxy':True,'actual_R2B_roof_service_module_measured_host':True,'actual_secondary_service_court_rear_partitions':True,'actual_stepped_skyline_penthouse':True,'actual_gallery_door_clear_width_m':.90,'actual_gallery_door_clear_height_m':2.18,'no_gameplay_roof_access_claim':True,'actual_local_wet_helper_and_evaluated_optical_path':True,'actual_rooted_refuse_in_recess':True,'selected_profile_count':len(PROFILE_ROWS),'actual_high_bridge_source_base_contact_gate':True,'causal_local_weather_fields':len(weather_rows),'new_R5_ivy_context_hold_existing_three_retained':True,'fine_local_repair_calibration_G_actual_receipt_sha256':'4cee1375effd2992b2ae25f350843b1309a69085f4910feb6dcbc8250779dd2d'}
write_json('SOURCE_RECEIPT.json',receipt)
stage('actual_editable_blend_saved')
# Same actual scene/camera/lighting/geometry; water primary, then exact dry and damp image controls.
for condition,fn in (('water','street_eye.png'),('dry','street_eye_dry.png'),('damp','street_eye_damp.png')):
 wm.set_condition(wetcontrols,condition);s.camera=street;render_checked(fn);stage('street_actual_'+condition+'_render_finished')
wm.set_condition(wetcontrols,'water');s.camera=roofcam;render_checked('roof_macro.png');stage('roof_actual_render_finished')
s.camera=macrocam;render_checked('secondary_court_macro.png');stage('secondary_court_actual_macro_finished')
write_json('STAGE_TIMINGS.json',{'state':'actual_cpu_scene_stage_timings_not_native','elapsed_cumulative_s':STAGES,'direct_cylinder_count':CYLCOUNT,'isolated_helper_benchmark_only':True})
print('R12E2F_ACTUAL_STREET_AND_ROOF_RENDER',flush=True)
