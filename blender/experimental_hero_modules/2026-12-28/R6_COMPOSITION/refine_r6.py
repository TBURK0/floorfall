"""Exact R5 -> widened corner market pocket, actual architecture not props. Separate saved copy."""
import bpy,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector
H=Path(__file__).resolve().parent;PRE=H.parent/'R5/Floorfall_A01_Kestrel_Mini_Alley_R5.blend'
assert hashlib.sha256(PRE.read_bytes()).hexdigest()=='ad8082722938aff83062070536126c0066828a5bd545865149bbd9f4da575229'
bpy.ops.wm.open_mainfile(filepath=str(PRE));S=bpy.context.scene;R=random.Random(67282)
C=bpy.data.collections.new('R6 | widened corner market, purposeful service architecture');S.collection.children.link(C)
R5=bpy.data.collections['R5 | lateral market route, repaired context & roof hierarchy'];V=bpy.data.collections['REVIEW | sky & cameras'];G=bpy.data.collections['ALLEY | shared ground & real service connections']
def mat(n):return bpy.data.materials[n]
cast=mat('Alley patched cement');steel=mat('Weathered folded galvanized gray');rust=mat('Aged rusty hardware');joint=mat('Dark mossed joint');glass=mat('Context aged glazing');void=mat('Recesses');asph=mat('Asphalt mottled weathered aggregate');damp=mat('Continuous damp asphalt shoulder');mineral=mat('R5 broad pale troweled cement repair');rough=mat('R5 coarse cool cement field');rubber=mat('Alley cable jacket');roof=mat('Weathered faded rooftop metal')
def material(name,c0,c1,rough=.72,metal=0,scale=3,grain=.009,streak=False):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c0,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 geo=n.new('ShaderNodeNewGeometry');pos=geo.outputs['Position'];noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=4;noise.inputs['Roughness'].default_value=.64
 if streak:
  vv=n.new('ShaderNodeVectorMath');vv.operation='MULTIPLY';vv.inputs[1].default_value=(1.5,1.5,.24);l.new(pos,vv.inputs[0]);pos=vv.outputs[0]
 l.new(pos,noise.inputs['Vector']);ra=n.new('ShaderNodeValToRGB');ra.color_ramp.elements[0].position=.22;ra.color_ramp.elements[0].color=(*c0,1);ra.color_ramp.elements[1].position=.76;ra.color_ramp.elements[1].color=(*c1,1);l.new(noise.outputs['Fac'],ra.inputs[0]);l.new(ra.outputs[0],p.inputs['Base Color'])
 q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=27;q.inputs['Detail'].default_value=2;l.new(geo.outputs['Position'],q.inputs['Vector']);bb=n.new('ShaderNodeBump');bb.inputs['Distance'].default_value=grain;bb.inputs['Strength'].default_value=.29;l.new(q.outputs['Fac'],bb.inputs['Height']);l.new(bb.outputs[0],p.inputs['Normal']);return m
teal=material('R6 salvaged faded petrol enamel',(.042,.105,.102),(.19,.30,.26),.54,.44,2.1,.006,True)
brown=material('R6 aged brown oxide-coated flashing',(.06,.033,.018),(.27,.13,.053),.67,.48,2.9,.009,True)
paper=material('R6 damp paper ochre and gray',(.14,.12,.081),(.29,.26,.17),.86,0,5,.005)
floor_mat=material('R6 worn ash cement threshold',(.105,.12,.115),(.25,.25,.21),.76,0,1.7,.018)
dark=material('R6 dark olive door timber',(.039,.058,.048),(.12,.16,.11),.74,0,3,.009,True)
glow=mat('R4 glow_a warm practical')
# Clone actual packed wall scan role (1.2m metric UV) for close pocket architecture only; preserve origin role and every existing user.
close_rough=rough.copy();close_rough.name='R6 close ash cast CC0 wall';rn=close_rough.node_tree.nodes
normmaps=[n for n in rn if n.bl_idname=='ShaderNodeNormalMap'];assert len(normmaps)==1;normmaps[0].inputs['Strength'].default_value=.18
for t in [n for n in rn if n.bl_idname=='ShaderNodeTexImage']:
 assert t.image and t.image.packed_file and tuple(t.image.size)==(2048,2048)
def mesh_obj(n,v,f,material,c=C):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);c.objects.link(o);me.materials.append(material)
 if material==close_rough:
  uv=me.uv_layers.new(name='R5 CC0 metric wall 1.2m')
  for f in me.polygons:
   normal=f.normal;axis=max(range(3),key=lambda k:abs(normal[k]));sign=1 if normal[axis]>=0 else -1
   for li in f.loop_indices:
    p=me.vertices[me.loops[li].vertex_index].co
    if axis==0:u=p.y*sign;v=p.z
    elif axis==1:u=-p.x*sign;v=p.z
    else:u=p.x*sign;v=p.y
    uv.data[li].uv=(u/1.2,v/1.2)
 return o
def box(n,loc,dim,m,c=C,b=.022):
 x,y,z=loc;dx,dy,dz=(q*.5 for q in dim);v=[(x+i*dx,y+j*dy,z+k*dz) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 o=mesh_obj(n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,c)
 if b:
  md=o.modifiers.new('Edges catch light','BEVEL');md.width=min(b,min(dim)*.22);md.segments=1
 return o
def rod(n,a,b,r,m,c=C,ns=8):
 a,b=Vector(a),Vector(b);e=(b-a).normalized();u=e.cross(Vector((0,0,1)))
 if u.length<.01:u=e.cross(Vector((0,1,0)))
 u.normalize();w=e.cross(u);verts=[p+r*(u*math.cos(j*2*math.pi/ns)+w*math.sin(j*2*math.pi/ns)) for p in [a,b] for j in range(ns)]
 return mesh_obj(n,verts,[tuple(reversed(range(ns))),tuple(range(ns,2*ns))]+[(j,(j+1)%ns,(j+1)%ns+ns,j+ns) for j in range(ns)],m,c)
def cable(n,pts,r,m):
 d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2;d.resolution_u=8;s=d.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
 for p,v in zip(s.bezier_points,pts):p.co=v;p.handle_left_type=p.handle_right_type='AUTO'
 o=bpy.data.objects.new(n,d);C.objects.link(o);d.materials.append(m);return o
def area(n,loc,target,energy,size,color):
 d=bpy.data.lights.new(n,'AREA');d.energy=energy;d.color=color;d.shape='RECTANGLE';d.size=size;d.size_y=.12;o=bpy.data.objects.new(n,d);C.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def bounds(o):
 vv=[o.matrix_world@v.co for v in o.data.vertices];return [min(v[i] for v in vv) for i in range(3)],[max(v[i] for v in vv) for i in range(3)]
# Exact R5 source measured lateral opening x8.88667..13.04333; right branch wing starts x=13.04333.
x0=13.043333333333333;y0=-3.16;dy=(9.04-y0)/3;y1=y0+dy # .90667
# Only ground first west-facing side bay is removed (side's punched window + wall fields). Keep upper floors, adjoining street-side pier and slab.
terms=('branch side spandrel','branch side lintel','branch side jamb','branch side inset glazing','branch side track','branch side mullion','branch side sill')
removed=[]
for o in list(R5.objects):
 if o.type!='MESH' or not o.name.startswith('Far branch retained bay') or not any(t in o.name for t in terms):continue
 lo,hi=bounds(o);cy=(lo[1]+hi[1])*.5
 if y0-.05<cy<y1+.001 and hi[2]<3.47:
  removed.append({'name':o.name,'bounds':[lo,hi]});bpy.data.objects.remove(o,do_unlink=True)
assert 8<=len(removed)<=12,removed
# Existing riser along same corner is on exterior x0-.035, y=-2.06; relocate only lower portion that would divide storefront opening.
# Retain upper route, re-route underneath side jamb with elbows and wall mounts.
for o in list(R5.objects):
 if not o.name.startswith('Far branch retained bay branch drain vertical'):continue
 if o.type!='MESH':continue
 lo,hi=bounds(o);removed.append({'name':o.name,'bounds':[lo,hi]})
 bpy.data.objects.remove(o,do_unlink=True)
 # exact upper pipe rises from z3.48 above fascia to preserved roof outlet.
 xx=x0-.035;yy=y0+1.1
 rod('R6 retained upper rainwater riser',(xx,yy,3.48),(xx,yy,hi[2]),.065,steel)
 cable('R6 rerouted lower drainage elbow',[(xx,yy,3.5),(xx,yy,3.25),(xx,y1-.24,3.06),(xx,y1-.24,2.4),(xx,y1-.24,.32)],.060,steel)
 for z in [.71,1.6,2.6]:box('R6 lower drain corrected anchor',(x0+.035,y1-.24,z),(.22,.16,.13),brown)
# Remove lowest old pipe bracket in open bay; upper ones remain supported.
for o in list(R5.objects):
 if o.type=='MESH' and o.name.startswith('Far branch retained bay drain brace'):
  lo,hi=bounds(o)
  if hi[2]<3.48:
   removed.append({'name':o.name,'bounds':[lo,hi]});bpy.data.objects.remove(o,do_unlink=True)
# Structural corner pocket: side opening y0+.40..y1-.37, support columns both ends, retained load-bearing upper slab z3.6 and new lintel.
# New store front is recessed x0+1.38, giving sheltered market pocket depth1.38. Main lane remains open.
depth=1.55;back=x0+depth;lo=y0+.40;hi=y1-.38;span=hi-lo;my=(lo+hi)*.5
for yy in [y0+.19,y1-.19]:
 box('R6 true corner loadbearing pier',(x0+.17,yy,1.80),(.41,.38,3.32),close_rough,b=.035)
 box('R6 reinforced pier plinth',(x0+.135,yy,.31),(.45,.43,.38),mineral,b=.024)
box('R6 upper continuous corner lintel',(x0+.16,(y0+y1)/2,3.27),(.46,y1-y0-.02,.56),close_rough,b=.028)
box('R6 sheltered shop rear shell',(back+.12,my,1.57),(.24,span,2.86),close_rough,b=.024)
# side returns bound the actual empty interior and tie into retained side walls.
for yy in [lo-.095,hi+.095]:box('R6 tied return masonry wall',(x0+depth*.55,yy,1.56),(depth*.98,.19,2.84),close_rough,b=.022)
# Thin floor topping inside new recessed pocket, not floating; original retained floor slab top .14.
box('R6 worn continuous shop floor',(x0+depth*.5,my,.164),(depth-.045,span-.065,.048),floor_mat,b=.015)
# broad material hierarchy, muted reclaimed side cladding in back strip and hand-painted cream sill; original material stays on structural piers.
box('R6 reclaimed teal lower wall panel',(back-.025,my,.66),(.07,span-.14,1.0),teal,b=.014)
for j in range(4):box('R6 vertical panel seam rebate',(back-.073,lo+.16+j*(span-.32)/3,.66),(.045,.025,1.07),steel,b=.004)
# real recessed storefront split: open entrance left y lo .. lo+1.4, partially rolled metal shutter over broad opening center; side closed utility door.
# Recessed threshold x0+.83, front portal not blocking sheltered pocket.
fx=x0+.74;door_w=1.17;door_y=hi-.62;sh_lo=lo+.09;sh_hi=door_y-door_w*.5-.12;sh_w=sh_hi-sh_lo;sh_y=(sh_hi+sh_lo)/2
for yy in [sh_lo,sh_hi,door_y-door_w*.5,door_y+door_w*.5]:
 box('R6 formed steel storefront jamb',(fx,yy,1.57),(.15,.11,2.81),steel,b=.014)
box('R6 continuous folded steel storefront header',(fx,my,2.98),(.24,span+.04,.20),brown,b=.028)
box('R6 shutter winding housing',(fx-.04,sh_y,2.78),(.36,sh_w+.18,.37),teal,b=.036)
for i in range(10):
 z=2.60-i*.071
 box('R6 raised shutter interlocking pressed slat',(fx-.07,sh_y,z),(.095,sh_w-.045,.067),steel,b=.007)
for yy in [sh_lo+.035,sh_hi-.035]:box('R6 shutter rail channel',(fx-.105,yy,1.50),(.15,.085,2.56),brown,b=.012)
box('R6 raised shutter end rail',(fx-.105,sh_y,1.91),(.14,sh_w,.115),rust,b=.012)
# Side closed utility leaf remains as a separate circulation/maintenance door. Distinct metal finish and quiet louvre pattern.
box('R6 closed maintenance door',(fx+.03,door_y,1.44),(.085,door_w-.13,2.42),teal,b=.020)
for zz in [.34,2.62]:box('R6 closed door edge reinforcement',(fx-.025,door_y,zz),(.10,door_w-.17,.07),steel,b=.010)
for j in range(9):box('R6 closed utility door vent',(fx-.027,door_y,2.01+j*.047),(.035,.65,.025),void,b=.002)
rod('R6 utility door lever',(fx-.08,door_y-.39,1.27),(fx-.20,door_y-.31,1.27),.028,rust)
# modest interior hint: actual empty architecture with floor/back/exposed beam, no assumed gameplay props. Opening has dark background but warm visible light.
box('R6 interior half-depth service lintel',(back-.34,my,2.82),(.66,span,.20),mineral,b=.021)
box('R6 shallow interior threshold repair',(fx+.33,sh_y,.192),(.64,sh_w-.07,.028),floor_mat,b=.006)
# Corner awning: folded galvanized/teal sheets tied into portal pillars, actual triangle rods and end drip edge.
awningx=x0-.38;awny=my;awningz=2.97
for j in range(17):
 yy=lo+.02+j*(span-.04)/16
 box('R6 corrugated corner market canopy',(awningx,yy,awningz-.052*math.sin(j*.76)),(.94,.16,.064),brown if j in [2,13] else steel,b=.009)
box('R6 bent canopy outboard edge',(x0-.88,my,awningz-.065),(.095,span+.20,.105),teal,b=.018)
for yy in [lo+.15,hi-.15]:
 rod('R6 canopy diagonal tie',(x0+.18,yy,3.40),(x0-.85,yy,2.95),.036,brown)
 rod('R6 canopy grounded cantilever',(x0+.15,yy,2.57),(x0-.82,yy,2.95),.041,steel)
 box('R6 canopy anchor plate',(x0+.11,yy,2.57),(.17,.18,.22),steel,b=.018)
# Pale-yellow actual corner work light in housing. Grounded warm pool on threshold and side road, no other invisible local light.
box('Lantern_R6 market light housing',(x0-.29,my,2.88),(.22,.49,.17),brown,b=.020)
box('Lantern_R6 glow_a ribbed diffuser',(x0-.421,my,2.845),(.054,.37,.083),glow,b=.008)
for yy in [my-.12,my+.12]:box('Lantern_R6 grille protection',(x0-.46,yy,2.845),(.065,.027,.15),steel,b=.005)
area('R6 market practical work light',(x0-.485,my,2.82),(x0-.72,my,.16),51,.38,(1,.82,.48))
# Non-luminous navigation identity perpendicular blade, visible face from branch and main road.
# Sign is fitted to actual corner pier with two bolts and paired iron struts.
for zz in [2.49,3.01]:box('Blade_R6 anchored support',(x0-.23,y0+.20,zz),(.79,.085,.085),brown,b=.009)
box('Blade_R6 faded painted flag',(x0-.64,y0+.20,2.75),(.65,.11,.65),teal,b=.031)
for s in [-1,1]:
 yy=y0+.20+s*.061
 for k in range(3):
  xx=x0-.85+k*.19
  rod('Blade_R6 worn invented glyph',(xx,yy,2.53),(xx+.08,yy,2.88),.018,paper)
  rod('Blade_R6 worn invented glyph cap',(xx-.022,yy,2.79),(xx+.12,yy,2.79),.012,paper)
# Fitted control box and service wiring, correct route to lower riser. No dangling arbitrary objects.
box('R6 old switching case',(x0-.04,hi-.05,1.57),(.15,.29,.36),teal,b=.017)
box('R6 switching case latch',(x0-.145,hi-.05,1.57),(.065,.07,.11),brown,b=.008)
cable('R6 grounded service loom',[(x0-.12,hi-.05,1.74),(x0-.13,hi-.05,2.23),(x0-.08,hi-.17,2.78),(x0-.13,hi-.17,3.30),(x0-.11,hi-.38,3.43)],.027,rubber)
for zz in [2.09,2.28,2.60]:box('R6 service loom clamp',(x0-.085,hi-.06,zz),(.10,.10,.07),steel,b=.008)
# Real clear widened corner: remove only actual right raised branch curb/sidewalk pieces within y=-3.27..0.60; reconstruct partial edges.
# Existing branch design left curb inner x9.5067; right curb inner x12.423, clear 2.9166. Pocket set-back increases reachable space, no lane narrowed.
cutlo=y0-.08;cuthi=hi+.13;carved=[]
for o in list(R5.objects):
 if o.type!='MESH' or not o.name.startswith(('North branch curb segment','North branch side pedestrian strip')):continue
 loB,hiB=bounds(o);cx=(loB[0]+hiB[0])*.5
 if cx<x0-1.0 or hiB[1]<=cutlo or loB[1]>=cuthi:continue
 old=o.name;mat0=o.data.materials[0];carved.append({'name':old,'bounds':[loB,hiB]});bpy.data.objects.remove(o,do_unlink=True)
 for a,b in [(loB[1],min(hiB[1],cutlo)),(max(loB[1],cuthi),hiB[1])]:
  if b-a>.045:box('R6 retained branch edge '+old,(cx,(a+b)*.5,(loB[2]+hiB[2])*.5),(hiB[0]-loB[0],b-a,hiB[2]-loB[2]),mat0,b=.018)
assert len(carved)>=3,carved
# Low ramp from existing asphalt to pocket and old threshold. All pavers terminate at real structural slab edge x0 with no overlap.
roadx=x0-.66;platformx=x0-.025
for j in range(4):
 yy=cutlo+(j+.5)*(cuthi-cutlo)/4;w=(cuthi-cutlo)/4-.026
 vs=[(roadx,yy-w*.5,0),(platformx,yy-w*.5,.14),(platformx,yy+w*.5,.14),(roadx,yy+w*.5,0),(roadx,yy-w*.5,-.08),(platformx,yy-w*.5,-.08),(platformx,yy+w*.5,-.08),(roadx,yy+w*.5,-.08)]
 mesh_obj('R6 beveled corner sidewalk ramp',vs,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],floor_mat)
# local curb end returns rounded, weathered edge without projecting into walk route.
for yy in [cutlo,cuthi]:
 box('R6 corner curb return cap',(x0-.39,yy,.098),(.54,.22,.196),mineral,b=.055)
# One local gutter patch outside travel route. Worn path is shaped around actual drainage anchor rather than all-over splatter.
pts=[(x0-.67,cuthi-.08,.008),(x0-.98,cuthi-.19,.008),(x0-1.15,cuthi+.12,.008),(x0-.96,cuthi+.48,.008),(x0-.71,cuthi+.62,.008),(x0-.60,cuthi+.23,.008)]
mesh_obj('R6 corner localized damp asphalt scar',pts,[tuple(range(len(pts)))],damp)
# Trashbag placement pockets explicitly empty pending authenticated donor fit. No props intrude route.
pockets=[{'name':'recess return pocket near drain','center':[x0+.28,hi-.26,.164],'max_box':[.38,.40,.50],'route_clear_x':x0-.66},
 {'name':'sheltered inner corner utility pocket','center':[back-.23,lo+.24,.164],'max_box':[.38,.40,.50],'route_clear_x':x0-.66}]
# Low/mid tone exposure via physically plausible sky, no new unmotivated lights. More readable PBR sheen on actual ash cement and enamel.
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.98
bpy.data.objects['Overcast visible sky aperture'].data.energy=7100
S.view_settings.exposure=.78
# Camera bypass: retain existing source cameras. Save a true matched R5 branch view plus new oblique pocket face and high overview.
def cam(n,loc,target,lens):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_end=200;o=bpy.data.objects.new(n,d);V.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
cam('R6 R5 matched clear branch',(10.05,-6.50,1.72),(11.30,13.4,2.48),25)
# eye x9.85, y−5.95 -> target x13.9,y.25: ray crosses north frontage x11.67 inside true branch.
cam('R6 market pocket junction',(9.85,-5.95,1.72),(13.80,.48,2.08),27)
# Additional wider lens from opposite branch edge shows both corner and deeper passage, not close wall crop.
cam('R6 market pocket side angle',(9.66,-2.45,1.72),(13.72,1.30,2.08),24)
cam('R6 rooftop corner network',(-14.8,-20.2,26.5),(12.0,-2.2,8.0),24)
S.camera=bpy.data.objects['R6 market pocket junction']
S.cycles.samples=16;S.cycles.use_denoising=False;S.render.threads_mode='FIXED';S.render.threads=2
D=bpy.context.evaluated_depsgraph_get();stats=[];close_owners=[]
for o in C.objects:
 if o.type not in ['MESH','CURVE']:continue
 e=o.evaluated_get(D);mm=e.to_mesh();mm.calc_loop_triangles();stats.append((o.name,len(mm.loop_triangles)));e.to_mesh_clear()
 if o.type=='MESH' and close_rough in o.data.materials[:]:close_owners.append(o.name)
assert max(v for _,v in stats)<17000 and close_owners
json.dump({'scope':'R6 actual experimental pocket, not AAA, no runtime navigation claim','R5_exact_sha':hashlib.sha256(PRE.read_bytes()).hexdigest(),'hero_A_B_unchanged':True,'removed_first_floor_branch_side_parts':removed,'removed_branch_raised_edges':carved,'original_route_clear':2.916666666666666,'new_recess_depth':depth,'recess_y_opening':[lo,hi],'recess_x_clear':[x0,back],'main_route_clear_x':[8.8866666667+.62,x0-.62],'real_scan_cloned_material':'R6 close ash cast CC0 wall','scan_owner_objects':close_owners,'scan_images_packed':True,'metric_uv_repeat':1.2,'normal_strength':.18,'empty_trashbag_placement_pockets':pockets,'new_chunks':len(stats),'new_eval_tris':sum(v for _,v in stats),'new_max_chunk_tris':max(v for _,v in stats),'R5_matched_camera':'R6 R5 matched clear branch'},open(H/'manifest_r6.json','w'),indent=2)
bpy.ops.wm.save_as_mainfile(filepath=str(H/'Floorfall_A01_Kestrel_Mini_Alley_R6.blend'),compress=True)
print('R6_SAVED',len(removed),len(carved),len(close_owners),len(stats),max(v for _,v in stats),flush=True)
