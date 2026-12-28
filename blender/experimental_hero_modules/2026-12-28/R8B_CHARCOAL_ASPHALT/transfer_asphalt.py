""" R8 actual road PBR material-only on exact R7 market. Original geometry/layout/cameras/light unchanged.
Use true 4m CC0 Asphalt04 dry base. Existing localized drainage meshes remain, masks fade into same dry base.
"""
import bpy,math,hashlib,json,struct
from pathlib import Path
from mathutils import Vector
import argparse,sys
P=argparse.ArgumentParser()
P.add_argument('--input',type=Path,required=True);P.add_argument('--input-sha256',required=True)
P.add_argument('--base-model',type=Path,required=True);P.add_argument('--base-sha256',required=True)
P.add_argument('--road-receipt',type=Path,required=True);P.add_argument('--raw-root',type=Path,required=True)
P.add_argument('--output',type=Path,required=True);P.add_argument('--verify-only',action='store_true')
args=P.parse_args(sys.argv[sys.argv.index('--')+1:])
SRC=args.input.resolve();BASE=args.base_model.resolve();OUT=args.output.resolve();H=OUT.parent;RAW=args.raw_root.resolve();H.mkdir(parents=True,exist_ok=True)
dig=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert Path(bpy.data.filepath).resolve()==SRC and dig(SRC)==args.input_sha256 and dig(BASE)==args.base_sha256 and SRC!=OUT and not OUT.exists()
road_receipt=json.load(open(args.road_receipt));assert road_receipt['source_sha256']==args.base_sha256 and road_receipt['same']
owners={o['owner']:o['before'] for o in road_receipt['owners']};assert len(owners)==21
def measured_scope():
    bpy.context.view_layer.update();S=bpy.context.scene;data={}
    for name,material in sorted(owners.items()):
        o=bpy.data.objects.get(name);assert o and o.type=='MESH' and len(o.data.materials)==1 and o.material_slots[0].material.name==material,(name,material)
        h=hashlib.sha256();h.update(struct.pack('<16d',*[p for row in o.matrix_world for p in row]))
        for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
        for f in o.data.polygons:h.update(struct.pack('<I',len(f.vertices)));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices));h.update(struct.pack('<I',f.material_index))
        for uv in o.data.uv_layers:
            h.update(uv.name.encode())
            for p in uv.data:h.update(struct.pack('<2f',*p.uv))
        data[name]=h.hexdigest()
    cameras={}
    for key in ['Alley eye northbound','R6 R5 matched clear branch']:
        c=bpy.data.objects[key];assert c.type=='CAMERA';cameras[key]=[list(float(v) for row in c.matrix_world for v in row),c.data.lens,c.data.clip_start,c.data.clip_end]
    return data,cameras
# Read-only exact base native road signatures, then exact latest target. No append or old scene overwrite.
bpy.ops.wm.open_mainfile(filepath=str(BASE));base_geometry,base_cameras=measured_scope()
bpy.ops.wm.open_mainfile(filepath=str(SRC));target_geometry,target_cameras=measured_scope()
assert base_geometry==target_geometry,'Road owners differ geometrically. Do not transfer old seam/shape assumptions.'
assert base_cameras==target_cameras,'Matched camera transforms differ; do not assert same photometric comparison.'
transfer={'target_sha256':args.input_sha256,'base_sha256':args.base_sha256,'reference_road_receipt_SHA256':dig(args.road_receipt),'road_owner_geometry_signatures':base_geometry,'exact_target_signatures_same':True,'matched_camera_matrices_and_intrinsics':base_cameras,'scope':'Native base and target opened sequentially, exact road-owner V/F/matrix/old UV/material role and camera equality. Original latest input not edited; separate copy only.'}
json.dump(transfer,open(H/'R8_transfer_native_scope.json','w'),indent=2)
print('R8_TRANSFER_NATIVE_SCOPE_CLEAR',len(owners),flush=True)
if args.verify_only:raise SystemExit(0)
receipt=json.load(open(RAW/'VERIFIED_ASPHALT_SUBSET_RECEIPT.json'));assert receipt['state']=='EXACT_CC0_ASPHALT04_SOURCE_RESTORED_NO_WET_RENDER_NOT_ART' and receipt['physical_repeat_m']==4.0
S=bpy.context.scene;bpy.context.view_layer.update()
UV='CC0_Asphalt04_Metric4m'
def fp():
 q=hashlib.sha256()
 for o in sorted(S.objects,key=lambda o:o.name):
  q.update(o.name.encode());q.update(o.type.encode());q.update(struct.pack('<16d',*[p for row in o.matrix_world for p in row]))
  if o.type=='MESH':
   for v in o.data.vertices:q.update(struct.pack('<3f',*v.co))
   for f in o.data.polygons:q.update(struct.pack('<I',len(f.vertices)));q.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices));q.update(struct.pack('<I',f.material_index))
   for uv in o.data.uv_layers:
    if uv.name==UV:continue
    q.update(uv.name.encode())
    for p in uv.data:q.update(struct.pack('<2f',*p.uv))
  if o.type=='LIGHT':q.update(str((o.data.type,o.data.energy,list(o.data.color),o.data.size if o.data.type=='AREA' else None)).encode())
  if o.type=='CAMERA':q.update(str((o.data.lens,o.data.clip_start,o.data.clip_end)).encode())
 q.update(str((S.camera.name,S.world.name,S.world.node_tree.nodes.get('Background').inputs[1].default_value,S.view_settings.exposure)).encode())
 return q.hexdigest()
before=fp();images={}
for role,col in [('diff','sRGB'),('nor_gl','Non-Color'),('rough','Non-Color')]:
 info=receipt['roles'][role];p=RAW/info['file'];assert p.stat().st_size==info['bytes'] and dig(p)==info['sha256']
 im=bpy.data.images.load(str(p),check_existing=False);im.name='CC0 Asphalt04 exact 2K '+role;im.colorspace_settings.name=col
 assert tuple(im.size)==(2048,2048);im.pack();assert im.packed_file and im.packed_file.size==info['bytes'];images[role]=im
def bounds(o):
 points=[o.matrix_world@v.co for v in o.data.vertices];return [[min(q[k] for q in points) for k in range(3)],[max(q[k] for q in points) for k in range(3)]]
def uv(o):
 m=o.data
 if m.users>1:o.data=m=m.copy()
 assert m.uv_layers.get(UV) is None
 uv=m.uv_layers.new(name=UV);M=o.matrix_world;nm=M.to_3x3().inverted().transposed()
 for f in m.polygons:
  n=(nm@f.normal).normalized();axis=max(range(3),key=lambda k:abs(n[k]));sgn=1 if n[axis]>=0 else -1
  for li in f.loop_indices:
   p=M@m.vertices[m.loops[li].vertex_index].co
   if axis==0:u,v=p.y*sgn,p.z
   elif axis==1:u,v=-p.x*sgn,p.z
   else:u,v=p.x*sgn,p.y
   uv.data[li].uv=(u/4,v/4)
# Actual existing procedural crack graph retained as a secondary localized seam story, attenuated to avoid doubled scan cracks.
old=bpy.data.materials['Asphalt mottled weathered aggregate'];dry=old.copy();dry.name='R8 CC0 Asphalt04 dry worn roadway 4m'
def M(n,l,op,x,y=None,z=None,label=''):
 q=n.new('ShaderNodeMath');q.operation=op;q.label=label
 for i,v in enumerate([x,y,z]):
  if v is None:continue
  if isinstance(v,bpy.types.NodeSocket):l.new(v,q.inputs[i])
  else:q.inputs[i].default_value=v
 return q.outputs[0]
def smooth(n,l,x,a,b,label=''):
 q=n.new('ShaderNodeMapRange');q.clamp=True;q.interpolation_type='SMOOTHERSTEP';q.label=label
 for k,v in [('Value',x),('From Min',a),('From Max',b)]:
  if isinstance(v,bpy.types.NodeSocket):l.new(v,q.inputs[k])
  else:q.inputs[k].default_value=v
 q.inputs['To Min'].default_value=0;q.inputs['To Max'].default_value=1
 return q.outputs[0]
def scalar_mix(n,l,a,b,t):return M(n,l,'ADD',a,M(n,l,'MULTIPLY',M(n,l,'SUBTRACT',b,a),t))
def mixcolor(n,l,a,b,t,label=''):
 q=n.new('ShaderNodeMixRGB');q.blend_type='MIX';q.label=label
 for idx,v in [(0,t),(1,a),(2,b)]:
  if isinstance(v,bpy.types.NodeSocket):l.new(v,q.inputs[idx])
  else:q.inputs[idx].default_value=v
 return q.outputs[0]
def multiply_color(n,l,a,c,label=''):
 q=n.new('ShaderNodeMixRGB');q.blend_type='MULTIPLY';q.label=label;q.inputs[0].default_value=1;l.new(a,q.inputs[1]);q.inputs[2].default_value=c
 return q.outputs[0]
def graph(m):
 n=m.node_tree.nodes;l=m.node_tree.links;p=next(q for q in n if q.type=='BSDF_PRINCIPLED');return n,l,p
n,l,p=graph(dry)
original_mix=p.inputs['Base Color'].links[0].from_node;assert original_mix.type=='MIX_RGB' and original_mix.inputs[0].is_linked and original_mix.inputs[1].is_linked
original_mask=original_mix.inputs[0].links[0].from_socket
uvn=n.new('ShaderNodeUVMap');uvn.uv_map=UV;uvn.label='Physical metric tile = 4.0m';tex={}
for role,im in images.items():
 t=n.new('ShaderNodeTexImage');t.image=im;t.name='R8 Asphalt04 '+role;t.label='Exact CC0 original 2K '+role;t.extension='REPEAT';l.new(uvn.outputs['UV'],t.inputs['Vector']);tex[role]=t
hue=n.new('ShaderNodeHueSaturation');hue.name='R8 aged mineral dry albedo';hue.inputs['Saturation'].default_value=.52;hue.inputs['Value'].default_value=.50;l.new(tex['diff'].outputs['Color'],hue.inputs['Color'])
# subtle world-scale aggregate age zones avoid tiling marks, preserve actual principal diffuse pattern
geo=n.new('ShaderNodeNewGeometry');no=n.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=.14;no.inputs['Detail'].default_value=3;l.new(geo.outputs['Position'],no.inputs['Vector'])
r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.16;r.color_ramp.elements[0].color=(.78,.79,.80,1);r.color_ramp.elements[1].position=.84;r.color_ramp.elements[1].color=(1.10,1.07,1.03,1);l.new(no.outputs['Fac'],r.inputs[0])
mm=n.new('ShaderNodeMixRGB');mm.blend_type='MULTIPLY';mm.inputs[0].default_value=.45;l.new(hue.outputs[0],mm.inputs[1]);l.new(r.outputs[0],mm.inputs[2])
l.new(mm.outputs[0],original_mix.inputs[1]);l.new(M(n,l,'MULTIPLY',original_mask,.34,label='Existing secondary crack/seam story restrained'),original_mix.inputs[0])
l.new(tex['rough'].outputs['Color'],p.inputs['Roughness'])
normal=n.new('ShaderNodeNormalMap');normal.name='R8 actual asphalt normal';normal.uv_map=UV;normal.space='TANGENT';normal.inputs['Strength'].default_value=.40;l.new(tex['nor_gl'].outputs['Color'],normal.inputs['Color'])
bump=p.inputs['Normal'].links[0].from_node;assert bump.type=='BUMP';bump.name='R8 restrained inherited grain bump';bump.inputs['Distance'].default_value=.010;bump.inputs['Strength'].default_value=.09;l.new(normal.outputs[0],bump.inputs['Normal'])
p.inputs['Metallic'].default_value=0;p.inputs['IOR'].default_value=1.46
dry['source']='Poly Haven Asphalt04 original 2K CC0 dry road, actual 4m mapping; no AO';dry['scope']='Dry actual source rough map, nonmetal, previous crack mask at 34%';dry['tile_m']=4.0
# Dry resurfacing patches share actual map and metric phase, vary age lightly; new patch boundary unchanged.
patchM={}
def patchmat(style):
 if style not in patchM:
  m=dry.copy();m.name='R8 CC0 Asphalt04 resurfaced '+style
  m.node_tree.nodes['R8 aged mineral dry albedo'].inputs['Value'].default_value=.42 if style=='older darker' else .56
  m['scope']='Existing physical resurfacing patch, same true map phase, subdued dry age distinction';patchM[style]=m
 return patchM[style]
# Overlay meshes do not get uniformly black material. Their wet factor is 0 by actual boundary,
# and shader outputs exact dry base at zero. Use source XY analytic lateral mask for long gutters;
# measured polygon min elliptical boundary radius for existing local puddles.
def wet_material(o,mode):
 m=dry.copy();m.name=('R8 CC0 Asphalt04 '+mode+' '+o.name)[:62]
 n,l,p=graph(m);oldbase=p.inputs['Base Color'].links[0].from_socket;oldrough=p.inputs['Roughness'].links[0].from_socket
 geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Position'],sep.inputs[0]);X,Y=sep.outputs['X'],sep.outputs['Y'];b=bounds(o);cx=(b[0][0]+b[1][0])/2;cy=(b[0][1]+b[1][1])/2
 if mode=='connected damp shoulder':
  # Exact source gutter center/side and irregular width formula from R3 authored mesh. Fade at road-side boundary.
  side=1 if cy>-6 else -1;y0=-4.65 if side==1 else -7.69;width=.48 if side==1 else .45
  w=M(n,l,'ADD',width,M(n,l,'ADD',M(n,l,'MULTIPLY',M(n,l,'SINE',M(n,l,'MULTIPLY',X,.47)),.22),M(n,l,'MULTIPLY',M(n,l,'SINE',M(n,l,'MULTIPLY',X,1.62)),.13)))
  d=M(n,l,'MULTIPLY',M(n,l,'SUBTRACT',y0,Y),side)
  # near-curb edge physically attached; wet strength falls smoothly before outer boundary.
  mask=M(n,l,'SUBTRACT',1,smooth(n,l,d,M(n,l,'MULTIPLY',w,.44),M(n,l,'MULTIPLY',w,.90),'Fade connected road-side edge'))
  # endpoint fade; strips terminate in exact road boundaries.
  end1=smooth(n,l,X,b[0][0],b[0][0]+.5);end2=M(n,l,'SUBTRACT',1,smooth(n,l,X,b[1][0]-.5,b[1][0]));mask=M(n,l,'MULTIPLY',mask,M(n,l,'MULTIPLY',end1,end2))
  mask=M(n,l,'MULTIPLY',mask,.90)
  core=0;shape={'kind':'native authored strip function','bounds':b,'side':side,'y0':y0,'width':width}
 else:
  rx=(b[1][0]-b[0][0])/2;ry=(b[1][1]-b[0][1])/2;assert min(rx,ry)>.02
  # measured actual native boundary; ensure smooth blend reaches dry before every polygon edge.
  verts=[o.matrix_world@v.co for v in o.data.vertices]
  rmin=min(math.sqrt(((p.x-cx)/rx)**2+((p.y-cy)/ry)**2) for p in verts);assert .3<rmin<1.4,(o.name,rmin)
  dx=M(n,l,'DIVIDE',M(n,l,'SUBTRACT',X,cx),rx);dy=M(n,l,'DIVIDE',M(n,l,'SUBTRACT',Y,cy),ry)
  rnorm=M(n,l,'SQRT',M(n,l,'ADD',M(n,l,'MULTIPLY',dx,dx),M(n,l,'MULTIPLY',dy,dy)))
  mask=M(n,l,'SUBTRACT',1,smooth(n,l,rnorm,.44*rmin,.90*rmin,'Dry edge before measured native polygon boundary'))
  # Only genuine tiny curb-connected rain remnant gets low-roughness core; all other damp scars remain asphalt.
  core=M(n,l,'SUBTRACT',1,smooth(n,l,rnorm,.15*rmin,.46*rmin,'Localized shallow puddle core')) if mode=='small rain remnant' else 0
  shape={'kind':'measured irregular polygon radius envelope','bounds':b,'center':[cx,cy],'radii':[rx,ry],'smallest_boundary_normalized_radius':rmin}
 dark=multiply_color(n,l,oldbase,(.56,.59,.63,1),'Damp aggregate retained, not opaque painted black')
 l.new(mixcolor(n,l,oldbase,dark,mask,'Actual source diffuse with causal wetness mask'),p.inputs['Base Color'])
 dampR=scalar_mix(n,l,.22,.32,oldrough)
 rr=scalar_mix(n,l,oldrough,dampR,mask)
 strength=scalar_mix(n,l,.40,.12,mask);grain=scalar_mix(n,l,.09,.032,mask)
 ior=1.46
 if mode=='small rain remnant':
  rr=scalar_mix(n,l,rr,.062,core);strength=scalar_mix(n,l,strength,.035,core);grain=scalar_mix(n,l,grain,.008,core);ior=scalar_mix(n,l,1.46,1.333,core)
 l.new(rr,p.inputs['Roughness']);l.new(strength,n['R8 actual asphalt normal'].inputs['Strength']);l.new(grain,n['R8 restrained inherited grain bump'].inputs['Strength'])
 if isinstance(ior,bpy.types.NodeSocket):l.new(ior,p.inputs['IOR'])
 else:p.inputs['IOR'].default_value=ior
 p.inputs['Metallic'].default_value=0
 m['scope']='Existing actual drainage mesh only; same dry scan at mask0; damp rough .22..32; puddle core .062 only tiny real remnant; no metallic/AO'
 return m,shape
# Match actual authored road geometry and material role; no broad arbitrary material name replace.
spec=[]
for o in list(S.objects):
 if o.type!='MESH' or len(o.data.materials)!=1:continue
 oldm=o.data.materials[0]
 if oldm is None:continue
 name=o.name
 if name.startswith(('Continuous compacted road subgrade','North branch continuous road extension')) and oldm.name=='Asphalt mottled weathered aggregate':
  mode='dry road';m=dry;shape={'bounds':bounds(o)}
 elif name.startswith('Local older asphalt resurfacing patch') and oldm.name=='Asphalt weathered patch':
  mode='dry resurfacing';b=bounds(o);style='older darker' if ((b[0][0]+b[1][0])/2)<5 else 'recent lighter';m=patchmat(style);shape={'bounds':b,'style':style}
 elif name.startswith('Connected wet asphalt gutter shoulder') and oldm.name=='Continuous damp asphalt shoulder':
  mode='connected damp shoulder';m,shape=wet_material(o,mode)
 elif name.startswith(('Branch localized damp low spot','R6 corner localized damp asphalt scar')) and oldm.name=='Continuous damp asphalt shoulder':
  mode='local damp scar';m,shape=wet_material(o,mode)
 elif name.startswith('Small irregular wet drain remnant') and oldm.name=='Shallow gutter rain remnants':
  b=bounds(o);cy=(b[0][1]+b[1][1])/2
  assert min(abs(cy+4.65),abs(cy+7.69))<.35,(o.name,cy)
  mode='small rain remnant';m,shape=wet_material(o,mode)
 else:continue
 # No geometry or face material index edits. Object slot override leaves original material datablocks untouched.
 uv(o);o.material_slots[0].link='OBJECT';o.material_slots[0].material=m
 spec.append({'owner':o.name,'before':oldm.name,'after':m.name,'mode':mode,'shape':shape})
from collections import Counter
counts=Counter(x['mode'] for x in spec)
assert counts=={'dry road':2,'dry resurfacing':4,'connected damp shoulder':2,'local damp scar':7,'small rain remnant':6},counts
bpy.context.view_layer.update();after=fp();assert before==after,(before,after)
report={'status':'ACTUAL CORRECTED CHARCOAL CC0 ASPHALT04 MATERIAL-ONLY EXPERIMENT, NOT AAA','source_sha256':dig(SRC),'transfer_scope_SHA256':dig(H/'R8_transfer_native_scope.json'),'original_geometry_faceUV_index_pose_camera_lights_fingerprint':before,'after':after,'same':True,'source_receipt':receipt,'source_metric_tile_m':4.0,'packed_role_bytes':{r:i.packed_file.size for r,i in images.items()},'affected_counts':dict(counts),'owners':spec,'dry':'Source rough map direct .754..99, dry albedo .50 value/sat .52, actual GL normal .40 and inherited bump reduced .09/.010, old crack mask .34','wet':'Only existing drainage geometry. Same dry shader edge, damp mask color .56/.59/.63, rough .22–.32 from actual map, normal .12; existing tiny rain remnant core .062 rough normal .035 IOR1.333; no metallic or AO, no giant water planes.','cameras':'Preserved exact saved R7 main/branch/junction; no scene geometry or light edit.'}
json.dump(report,open(H/'R8_asphalt_receipt.json','w'),indent=2)
S['R8 road material']='True original CC0 Asphalt04 and causal existing drains only; geometry/light/camera unchanged, experimental not AAA'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True);print('R8B_CHARCOAL_ASPHALT_SAVED',dict(counts),before,flush=True)
