"""Original procedural material B, exact A scene/camera/light; no external scan or queue approval."""
import bpy, math, hashlib,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;A=D.parent/'floorfall_cloud_r12_material';SRC=A/'R12_material_study_cpu.blend'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(SRC)=='d284db61fcefebf157830502fe5fb02135fd6b2dc40543b096abf9055baed5cc'
assert Path(bpy.data.filepath).resolve()==SRC
assert sha(A/'ACTUAL_CLOUD_STUDY_RECEIPT.json')=='b74b9d484bfc140e54113380c26ec6d94a4e529d2b470150b7545300486f5439'
s=bpy.context.scene;metric=bpy.data.objects['Metric world origin (1 Blender unit = 1 metre)'];cam=s.camera;sun=bpy.data.objects['Broad overcast directional sunlight'];world=s.world
# Controls captured before and after, no framing/grade/light shift.
def controls():
 return {'camera_matrix':[list(r)for r in cam.matrix_world],'lens':cam.data.lens,'sun_matrix':[list(r)for r in sun.matrix_world],'sun_energy':sun.data.energy,'sun_angle':sun.data.angle,'world_bg':list(world.node_tree.nodes.get('Background').inputs[0].default_value),'world_strength':world.node_tree.nodes.get('Background').inputs[1].default_value,'exposure':s.view_settings.exposure,'view_transform':s.view_settings.view_transform,'look':s.view_settings.look,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage]}
old_controls=controls();changes=[]
def node(m,t,label=''):
 n=m.node_tree.nodes.new(t);n.label=label;return n
def put(m,n,k,v):
 if isinstance(v,bpy.types.NodeSocket):m.node_tree.links.new(v,n.inputs[k])
 else:n.inputs[k].default_value=v
def mathn(m,op,a,b=None,label=''):
 n=node(m,'ShaderNodeMath',label);n.operation=op;put(m,n,0,a)
 if b is not None:put(m,n,1,b)
 return n.outputs[0]
def rng(m,x,a,b,c,d,label=''):
 n=node(m,'ShaderNodeMapRange',label);n.clamp=True;put(m,n,'Value',x);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=c;n.inputs['To Max'].default_value=d;return n.outputs['Result']
def mix(m,a,b,f,label=''):
 n=node(m,'ShaderNodeMixRGB',label);put(m,n,0,f);put(m,n,1,a);put(m,n,2,b);return n.outputs[0]
def src(m,bs,k):
 a=bs.inputs[k];return a.links[0].from_socket if a.is_linked else (tuple(a.default_value)if k=='Base Color'else a.default_value)
def noise(m,v,scale,detail=3):
 n=node(m,'ShaderNodeTexNoise');put(m,n,'Vector',v);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.72;return n.outputs['Fac']
def vector(m):
 n=node(m,'ShaderNodeTexCoord','Shared metric 1m');n.object=metric;v=n.outputs['Object'];sp=node(m,'ShaderNodeSeparateXYZ');put(m,sp,0,v);return v,sp.outputs['X'],sp.outputs['Y'],sp.outputs['Z']
def ramp(m,v,c0,c1,a=.20,b=.80):
 n=node(m,'ShaderNodeValToRGB');n.color_ramp.elements[0].position=a;n.color_ramp.elements[0].color=(*c0,1);n.color_ramp.elements[1].position=b;n.color_ramp.elements[1].color=(*c1,1);put(m,n,'Fac',v);return n.outputs['Color']
def prod(m,a,b):return mathn(m,'MULTIPLY',a,b)
def maxn(m,a,b):return mathn(m,'MAXIMUM',a,b)
def dist(m,a,b):return mathn(m,'ABSOLUTE',mathn(m,'SUBTRACT',a,b))
def ellipse(m,x,z,cx,cz,rx,rz,variation):
 # Actual finite local support, irregular boundary from noise; max radius factor1.12.
 dx=mathn(m,'DIVIDE',dist(m,x,cx),rx);dz=mathn(m,'DIVIDE',dist(m,z,cz),rz);r=mathn(m,'SQRT',mathn(m,'ADD',prod(m,dx,dx),prod(m,dz,dz)));r=mathn(m,'ADD',r,rng(m,variation,.2,.8,-.12,.1));return rng(m,r,.48,1,1,0)
def stretch(m,v,scale):
 n=node(m,'ShaderNodeVectorMath','Anisotropic flowing dirt, world metric');n.operation='MULTIPLY';put(m,n,0,v);put(m,n,1,scale);return n.outputs['Vector']
def streak(m,x,z,v,c,top,L,w):
 # Width is finite and shrinks downward. Root anchored to actual fastener/drip seat.
 d=mathn(m,'SUBTRACT',top,z);a=rng(m,d,0,.018,0,1);b=rng(m,d,L*.42,L,1,0);width=rng(m,d,0,L,w,.009)
 n=noise(m,stretch(m,v,(9.,1.,1.1)),6,3);warp=rng(m,n,.2,.8,-.022,.022);delta=mathn(m,'ABSOLUTE',mathn(m,'SUBTRACT',x,mathn(m,'ADD',c,warp)));ratio=mathn(m,'DIVIDE',delta,width);e=rng(m,ratio,.15,1,1,0)
 grain=noise(m,stretch(m,v,(12.,1.,.8)),11,2);return prod(m,prod(m,prod(m,a,b),e),rng(m,grain,.23,.75,.46,1))
def apply_concrete(m,roots,patches):
 bs=m.node_tree.nodes.get('Principled BSDF');v,x,y,z=vector(m);origc=src(m,bs,'Base Color');origr=src(m,bs,'Roughness');orign=src(m,bs,'Normal')
 # Restrict to panel front surface slab, not arbitrary backside transfer.
 front=rng(m,dist(m,y,0),.013,.036,1,0);mask=0.
 for c,top,L,w in roots:mask=maxn(m,mask,streak(m,x,z,v,c,top,L,w))
 mask=prod(m,mask,front);weather=noise(m,v,18,5);wetcolor=ramp(m,weather,(.034,.030,.023),(.106,.091,.067))
 # Darkening is local linear albedo (not black shadows), damp area less rough than exposed aggregate.
 c=mix(m,origc,wetcolor,prod(m,mask,.78),'gravity anchored stain');r=mathn(m,'SUBTRACT',origr,prod(m,mask,.24))
 local=0.;n2=noise(m,v,14,4)
 for cx,cz,rx,rz in patches:local=maxn(m,local,ellipse(m,x,z,cx,cz,rx,rz,n2))
 local=prod(m,local,front);coarse=noise(m,v,38,5);fine=noise(m,v,155,3);aggregate=ramp(m,coarse,(.095,.084,.065),(.42,.39,.32),.22,.77);aggregate=mix(m,aggregate,ramp(m,fine,(.06,.053,.043),(.43,.40,.34)),.18)
 c=mix(m,c,aggregate,prod(m,local,.82),'local old spall and exposed aggregate');r=mix(m,(0,0,0,1),(0,0,0,1),0) if False else mathn(m,'MINIMUM',1,mathn(m,'ADD',r,prod(m,local,.13)))
 bn=node(m,'ShaderNodeBump','Local coarse aggregate spall depth');bn.inputs['Strength'].default_value=.72;bn.inputs['Distance'].default_value=.009
 if isinstance(orign,bpy.types.NodeSocket):put(m,bn,'Normal',orign)
 put(m,bn,'Height',prod(m,local,mathn(m,'SUBTRACT',coarse,.42)));put(m,bs,'Normal',bn.outputs['Normal']);put(m,bs,'Base Color',c);put(m,bs,'Roughness',mathn(m,'MAXIMUM',.24,r))
 changes.append({'material':m.name,'roots':[list(o)for o in roots],'patches':[list(o)for o in patches],'full_metric_front_only':True})
# Actual source coordinates: bracket x=-1.37±.065,z=2.57/1.72/.80; cabinet backplate x.075..1.285 bottom1.01; not free-drip from pipe mouth.
CAST=bpy.data.materials['Cast concrete | weathered warm grey'];PRE=bpy.data.materials['Precast patch | pale mottled cement']
apply_concrete(CAST,[(-1.435,2.523,1.04,.068),(-1.305,2.523,.76,.054),(-1.435,1.673,.62,.048),(-1.305,.753,.48,.040)], [(-1.95,.82,.15,.13),(-.665,1.39,.075,.14),(-1.84,.20,.25,.15)])
apply_concrete(PRE,[(.075,1.01,.71,.070),(1.285,1.01,.66,.090)],[(.40,.72,.11,.10),(1.98,.72,.16,.11),(1.91,2.395,.19,.08)])
# Cabinet true door geometry copied to independent material with actual edge extent; body material distinct.
def recolor_steel(m,x0,x1,z0,z1,wearspots):
 bs=m.node_tree.nodes.get('Principled BSDF');v,x,y,z=vector(m);c=src(m,bs,'Base Color');r=src(m,bs,'Roughness');me=src(m,bs,'Metallic');norm=src(m,bs,'Normal');n=noise(m,v,18,5);micro=noise(m,v,140,4);coarse=noise(m,v,4.4,4)
 dx=mathn(m,'MINIMUM',dist(m,x,x0),dist(m,x,x1));dz=mathn(m,'MINIMUM',dist(m,z,z0),dist(m,z,z1));ed=mathn(m,'MINIMUM',dx,dz)
 width=rng(m,coarse,.24,.76,.012,.095);ratio=mathn(m,'DIVIDE',ed,width);edge=rng(m,ratio,.15,1,1,0);loss=prod(m,edge,rng(m,n,.28,.72,.22,1));spots=0.
 for cx,cz,rx,rz in wearspots:spots=maxn(m,spots,ellipse(m,x,z,cx,cz,rx,rz,n))
 loss=maxn(m,loss,prod(m,spots,rng(m,n,.28,.66,.25,.92)))
 # Exposed zones split oxidized nonmetal and bright bare metal contact scratches; metal not rust.
 rust=prod(m,loss,rng(m,coarse,.30,.64,.20,.95));bare=prod(m,loss,mathn(m,'SUBTRACT',1,rng(m,coarse,.30,.64,.20,.95)))
 c=mix(m,c,ramp(m,micro,(.12,.125,.110),(.31,.32,.30)),bare,'worn exposed steel');c=mix(m,c,ramp(m,n,(.055,.027,.015),(.29,.105,.031)),rust,'local oxidation only at coat loss');put(m,bs,'Base Color',c)
 # Roughness response stronger without turning an entire painted panel into reflective steel.
 r=mathn(m,'ADD',mathn(m,'SUBTRACT',r,prod(m,bare,.20)),prod(m,rust,.28));put(m,bs,'Roughness',mathn(m,'MINIMUM',.93,mathn(m,'MAXIMUM',.28,r)))
 me=mathn(m,'ADD',prod(m,me,mathn(m,'SUBTRACT',1,loss)),prod(m,bare,.85));put(m,bs,'Metallic',mathn(m,'MINIMUM',1,me));bn=node(m,'ShaderNodeBump','Paint loss fine surface step');bn.inputs['Distance'].default_value=.0025;bn.inputs['Strength'].default_value=.68
 if isinstance(norm,bpy.types.NodeSocket):put(m,bn,'Normal',norm)
 put(m,bn,'Height',prod(m,loss,micro));put(m,bs,'Normal',bn.outputs['Normal']);changes.append({'material':m.name,'edges':[x0,x1,z0,z1],'wearspots':wearspots})
body=bpy.data.materials['Cabinet oxide edge | desaturated coated steel'];door=bpy.data.objects['Cabinet hinged access door'];dm=body.copy();dm.name='B access leaf | chipped coating at actual door perimeter';door.data.materials[0]=dm
recolor_steel(body,.08,1.28,1.02,2.16,[(.11,2.10,.07,.055),(1.25,2.10,.06,.05)])
recolor_steel(dm,.148,1.212,1.085,1.58,[(.20,1.13,.08,.055),(1.16,1.13,.095,.06),(.20,1.52,.06,.04),(1.16,1.52,.06,.05),(1.02,1.30,.15,.071)])
# True shallow edge spall at concrete cast seam. Two actual convex prism cutters, no decal or floating chip.
def notch(name,objname,xedge,z,depth,height,side):
 o=bpy.data.objects[objname];boundary=xedge;inside=xedge+side*depth;poly=[(boundary-side*.008,z-height*.61),(inside,z-height*.20),(inside-side*.004,z+height*.28),(boundary-side*.008,z+height*.61)];vs=[(x,y,zz)for y in (-.04,.032)for x,zz in poly];f=[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4)for i in range(4)]
 # orientation robust after calc normals in mesh utility; cutter face direction chosen from signed polygon.
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],f);me.update();import bmesh
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update();cut=bpy.data.objects.new(name,me);s.collection.objects.link(cut)
 bpy.context.view_layer.objects.active=o;o.select_set(True);bo=o.modifiers.new(name,'BOOLEAN');bo.operation='DIFFERENCE';bo.solver='EXACT';bo.object=cut
 while o.modifiers.find(bo.name)>0:bpy.ops.object.modifier_move_up(modifier=bo.name)
 bpy.ops.object.modifier_apply(modifier=bo.name);bpy.data.objects.remove(cut,do_unlink=True)
 # Base mesh must remain closed, with geometry change; actual counts after Boolean.
 import collections
 edges=collections.Counter(tuple(sorted((p.vertices[i],p.vertices[(i+1)%len(p.vertices)]))) for p in o.data.polygons for i in range(len(p.vertices)))
 assert edges and all(n==2 for n in edges.values()) and len(o.data.vertices)>8
 changes.append({'physical_edge_spall':objname,'edge_x':boundary,'z':z,'depth_m':depth,'height_m':height,'base_mesh_manifold_edge_incidence':True,'actual_vertices':len(o.data.vertices)})
notch('B concrete edge chip upper','Real panel: middle cast',-.648,1.43,.025,.15,1)
notch('B concrete edge chip lower','Real panel: right repair lower',2.24,.39,.021,.11,-1)
assert controls()==old_controls
s.cycles.use_denoising=False;s.cycles.samples=64;s.render.threads_mode='FIXED';s.render.threads=4;s.render.filepath=str(D/'R12_material_B.png')
assert not (D/'R12_material_B.blend').exists() and not (D/'R12_material_B.png').exists()
s['Evidence']='B original procedural bounded wear study; not scanned, not portable, not AAA. Identical A camera and daylight.'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'R12_material_B.blend'))
(D/'B_ACTUAL_SOURCE_READBACK.json').write_text(json.dumps({'state':'ACTUAL_B_NODE_AND_GEOMETRY_NOT_ART_NOT_PORTABLE','A_blend_sha256':sha(SRC),'exact_A_camera_daylight_controls':old_controls,'actual_changes':changes,'no_external_scan':True},indent=2))
bpy.ops.render.render(write_still=True)
