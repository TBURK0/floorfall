"""Material-only comparison on exact Mini Alley R3. Three verified CC0 source roles.
Local repair fields only; no geometry, camera, light or compositional edits."""
import bpy, math, os, json, hashlib, struct
from pathlib import Path
from mathutils import Vector
import argparse,sys
from mathutils.bvhtree import BVHTree
P=argparse.ArgumentParser(description='Apply measured camera-visible repair cement to an exact scene copy')
P.add_argument('--input',required=True,type=Path)
P.add_argument('--input-sha256',required=True)
P.add_argument('--output',required=True,type=Path)
P.add_argument('--raw-root',required=True,type=Path)
P.add_argument('--wall-root',required=True,type=Path)
P.add_argument('--camera',default='Alley eye northbound')
P.add_argument('--width',type=int,default=960)
P.add_argument('--height',type=int,default=720)
P.add_argument('--step',type=int,default=6)
P.add_argument('--dose',default=.18,type=float,help='fraction of measured eligible visible repair pixels to cover, max .36 for scuffed floor scan')
P.add_argument('--measure-only',action='store_true')
P.add_argument('--baseline-luma',required=True,type=Path)
P.add_argument('--tone-dose',type=float,default=.62)
assert True
args=P.parse_args(sys.argv[sys.argv.index('--')+1:])
SRC=args.input.resolve();RAW=args.raw_root.resolve();OUT=args.output.resolve();D=OUT.parent
D.mkdir(parents=True,exist_ok=True)
assert OUT!=SRC and not OUT.exists(),(SRC,OUT)
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Path(bpy.data.filepath).resolve()==SRC and digest(SRC)==args.input_sha256
receipt=json.load(open(RAW/'VERIFIED_SUBSET_RECEIPT.json'))
assert receipt['state']=='EXACT_CC0_SCUFFED_CEMENT_SOURCE_RESTORED_NOT_ART'
assert 'worn indoor floor' in receipt['source_scope']
WALL=args.wall_root.resolve();wall_receipt=json.load(open(WALL/'VERIFIED_ROUGH_CONCRETE_SUBSET_RECEIPT.json'))
assert wall_receipt['state']=='EXACT_CC0_ROUGH_CONCRETE_WALL_SOURCE_RESTORED_NOT_ART' and wall_receipt['physical_repeat_m']==1.2
TILE=1.6
S=bpy.context.scene;camera=S.camera.name
assert bpy.data.objects.get(args.camera) and bpy.data.objects[args.camera].type=='CAMERA' and bpy.data.objects[args.camera].data.type=='PERSP'
assert 0<args.dose<=.36 and .15<=args.tone_dose<=.75 and 3<=args.step<=12
LUMA=json.load(open(args.baseline_luma));assert LUMA['size']==[args.width,args.height] and LUMA['step']==args.step
assert args.width>0 and args.height>0
# Pixel aspect for sampling must match the requested actual render. Do not save render overrides into the model.
assert S.render.pixel_aspect_x==S.render.pixel_aspect_y
bpy.context.view_layer.update()
def scene_fingerprint():
    h=hashlib.sha256()
    for o in sorted(S.objects,key=lambda a:a.name):
        h.update(o.name.encode());h.update(o.type.encode())
        h.update(struct.pack('<16d',*[v for row in o.matrix_world for v in row]))
        if o.type=='MESH':
            m=o.data
            for v in m.vertices:h.update(struct.pack('<3f',*v.co))
            for p in m.polygons:
                h.update(struct.pack('<I',len(p.vertices)));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
            for uv in m.uv_layers:
                # Additional material-layer UV permitted; source UV bytes remain exact.
                if uv.name.startswith('CC0_'):continue
                h.update(uv.name.encode())
                for v in uv.data:h.update(struct.pack('<2f',*v.uv))
        elif o.type=='LIGHT':
            h.update(str((o.data.type,o.data.energy,list(o.data.color),o.data.shadow_soft_size if o.data.type=='POINT' else None)).encode())
        elif o.type=='CAMERA':h.update(str((o.data.lens,o.data.clip_start,o.data.clip_end)).encode())
    h.update(str((S.camera.name,S.world.name,S.view_settings.view_transform,S.view_settings.look,S.view_settings.exposure)).encode())
    return h.hexdigest()
old_fp=scene_fingerprint()
imgs={}
UV='CC0_Cement_metric_1p6m';UV_WALL='CC0_RoughWall_metric_1p2m';WALL_TILE=1.2;wall_imgs={}
def uv_layer(o,uvname=UV,tile=TILE):
    me=o.data
    # Existing UV layers never edited. Mesh datablocks copied only if shared.
    if me.users>1:o.data=me=me.copy()
    assert me.uv_layers.get(uvname) is None
    uv=me.uv_layers.new(name=uvname)
    mw=o.matrix_world; normal_m=mw.to_3x3().inverted().transposed()
    for f in me.polygons:
        n=(normal_m@f.normal).normalized()
        # Choose tangent orientation with signed dominant axis; U×V points along polygon outward normal.
        dominant=max(range(3),key=lambda i:abs(n[i]));sign=1 if n[dominant]>=0 else -1
        if dominant==0:ui,vi=1,2;us=sign
        elif dominant==1:ui,vi=0,2;us=-sign
        else:ui,vi=0,1;us=sign
        for li in f.loop_indices:
            p=mw@me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv=(us*p[ui]/tile,p[vi]/tile)
    return uv
clones={}
def clone(orig,style):
    key=(orig.name,style)
    if key in clones:return clones[key]
    m=orig.copy();m.name=f'{orig.name} | CC0 scuffed cement {style}';n=m.node_tree.nodes;l=m.node_tree.links;pr=next(q for q in n if q.type=='BSDF_PRINCIPLED')
    # retain untouched original network and original procedural streak pattern in spatial mix.
    uv=n.new('ShaderNodeUVMap');uv.uv_map=UV;uv.label='Physical repeat 1.60m, metric UV on selected owners'
    tex={}
    for role,img in imgs.items():
        q=n.new('ShaderNodeTexImage');q.image=img;q.label='Exact original CC0: '+role;q.extension='REPEAT';q.interpolation='Linear';l.new(uv.outputs[0],q.inputs['Vector']);tex[role]=q
    hue=n.new('ShaderNodeHueSaturation');hue.inputs['Saturation'].default_value=.66 if style=='Ash repair' else .78
    hue.inputs['Value'].default_value=1.52 if style=='Ash repair' else 1.22
    l.new(tex['diff'].outputs['Color'],hue.inputs['Color'])
    old_color=pr.inputs['Base Color'].links[0].from_socket if pr.inputs['Base Color'].is_linked else None
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.label='Localized repair substrate, retain original weather'
    mix.inputs[0].default_value=.68 if style=='Ash repair' else .52
    if old_color:l.new(old_color,mix.inputs[1])
    else:mix.inputs[1].default_value=pr.inputs['Base Color'].default_value
    l.new(hue.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],pr.inputs['Base Color'])
    # source roughness actual 0.714..0.832; retain old larger procedural variation.
    old_rough=pr.inputs['Roughness'].links[0].from_socket if pr.inputs['Roughness'].is_linked else None
    rm=n.new('ShaderNodeMixRGB');rm.label='Preserve roughness hierarchy + original PBR scalar';rm.inputs[0].default_value=.42
    if old_rough:l.new(old_rough,rm.inputs[1])
    else:rm.inputs[1].default_value=(pr.inputs['Roughness'].default_value,)*3+(1,)
    l.new(tex['rough'].outputs['Color'],rm.inputs[2]);l.new(rm.outputs[0],pr.inputs['Roughness'])
    normal=n.new('ShaderNodeNormalMap');normal.uv_map=UV;normal.space='TANGENT';normal.inputs['Strength'].default_value=.65
    l.new(tex['nor_gl'].outputs['Color'],normal.inputs['Color'])
    # Layer source fine normal before existing procedural bump, so source wear not erased.
    previous=pr.inputs['Normal'].links[0].from_node if pr.inputs['Normal'].is_linked else None
    if previous and previous.type=='BUMP':l.new(normal.outputs[0],previous.inputs['Normal'])
    else:l.new(normal.outputs[0],pr.inputs['Normal'])
    m['source']='Poly Haven Scuffed Cement; CC0 1.0; exact 2K original trio; floor source used for fine repaired wall substrate, not claimed as wall scan'
    m['tile_metres']=TILE;m['scope']='Selective patch; preserve original material as separate datablock; no AO'
    clones[key]=m;return m


def tone_clone(orig,style):
    key=(orig.name,style)
    if key in clones:return clones[key]
    m=orig.copy();m.name=f'{orig.name[:38]} | {style} CC0 wall';n=m.node_tree.nodes;l=m.node_tree.links
    pr=next(q for q in n if q.type=='BSDF_PRINCIPLED');old=pr.inputs['Base Color'].links[0].from_socket if pr.inputs['Base Color'].is_linked else None
    uv=n.new('ShaderNodeUVMap');uv.uv_map=UV_WALL;uv.label='Physical repeat 1.20m, actual bare-cast CC0 wall'
    tex={}
    for role,img in wall_imgs.items():
        q=n.new('ShaderNodeTexImage');q.image=img;q.label='CC0 bare-cast wall original '+role;q.extension='REPEAT';q.interpolation='Linear';l.new(uv.outputs[0],q.inputs['Vector']);tex[role]=q
    hu=n.new('ShaderNodeHueSaturation');hu.label='Differentiated exposed ash or warm mineral cast field'
    hu.inputs['Saturation'].default_value=.48 if style=='Ash mineral field' else .72
    hu.inputs['Value'].default_value=.92 if style=='Ash mineral field' else .72
    l.new(tex['diff'].outputs['Color'],hu.inputs['Color'])
    mix=n.new('ShaderNodeMixRGB');mix.label='Actual wall source + inherited directional runoff';mix.inputs[0].default_value=.75 if style=='Ash mineral field' else .68
    if old:l.new(old,mix.inputs[1])
    else:mix.inputs[1].default_value=pr.inputs['Base Color'].default_value
    l.new(hu.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],pr.inputs['Base Color'])
    oldrough=pr.inputs['Roughness'].links[0].from_socket if pr.inputs['Roughness'].is_linked else None
    rm=n.new('ShaderNodeMixRGB');rm.label='Exact dry-cast roughness and existing weather variation';rm.inputs[0].default_value=.48
    if oldrough:l.new(oldrough,rm.inputs[1])
    else:rm.inputs[1].default_value=(pr.inputs['Roughness'].default_value,)*3+(1,)
    l.new(tex['rough'].outputs['Color'],rm.inputs[2]);l.new(rm.outputs[0],pr.inputs['Roughness'])
    nm=n.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map=UV_WALL;nm.inputs['Strength'].default_value=.28 if style=='Ash mineral field' else .23
    l.new(tex['nor_gl'].outputs['Color'],nm.inputs['Color'])
    prev=pr.inputs['Normal'].links[0].from_node if pr.inputs['Normal'].is_linked else None
    if prev and prev.type=='BUMP':l.new(nm.outputs[0],prev.inputs['Normal'])
    else:l.new(nm.outputs[0],pr.inputs['Normal'])
    m['scope']='Actual Poly Haven rough concrete bare-cast WALL source exact CC0 trio. Selective midtone field; original bump/roughness/weather retained. No AO.'
    m['tile_metres']=WALL_TILE;clones[key]=m;return m
# Runtime-camera sample is a native scene ray, then nearest authored face on original mesh,
# not a projected AABB or guessed per-face ROI. Only explicit source repair families.
from collections import Counter, defaultdict
A=bpy.data.collections['A01 | RECLAIMED SERVICE TENEMENT'];B=bpy.data.collections['HERO | Kestrel service tenement']
def world_center(o,f):return o.matrix_world@f.center
def world_normal(o,f):return (o.matrix_world.to_3x3().inverted().transposed()@f.normal).normalized()

candidates={};buckets=defaultdict(dict);group={}
# Source scan is worn floor only. Broaden visible concrete field selection with procedural
# tonal families rather than misleadingly assigning the floor image to whole elevations.
N=bpy.data.collections['CONTEXT ONLY | neighboring architecture']
for c in (A,B,N):
    for o in c.all_objects:
        if o.type!='MESH' or not o.data.materials:continue
        for f in o.data.polygons:
            if f.material_index>=len(o.data.materials):continue
            orig=o.data.materials[f.material_index]
            if not orig:continue
            p=world_center(o,f);n=world_normal(o,f)
            if abs(n.z)>.26 or f.area<.12 or p.z<.35:continue
            if c==A:
                if n.y>-.60 or not orig.name.startswith(('01 Salt-cured cast concrete','02 Pale mineral precast panels','03 Repairs','18 Exposed coarse repair mortar')):continue
                if not o.name.startswith(('Window sill spandrel','Concrete lintel','Window jamb panel','Side rainscreen cement panel','Localised irregular mortar repair','Load bearing pier','Reinforced header','Cast shear return')):continue
                repair=orig.name.startswith(('02 Pale mineral precast panels','03 Repairs','18 Exposed coarse repair mortar'))
                style='Ash repair' if orig.name.startswith('02 Pale') else 'Warm wear'
            elif c==B:
                if n.y<.60 or not orig.name.startswith(('Cement | repaired precast panel','Cement | shuttered spalled grey-green')):continue
                if not o.name.startswith(('Structure_','Facade_','Storefront_','Side facade_')):continue
                repair=orig.name.startswith('Cement | repaired precast panel')
                style='Ash repair' if p.z<4.2 else 'Warm wear'
            else:
                if not orig.name.startswith('Alley patched cement') or not any(k in o.name for k in ['load pier','actual opening cement field','concrete cap beam','structural party return']):continue
                repair=False
            if not repair:
                style='Ash mineral field' if p.z<4.1 else 'Warm mineral field'
            buckets[o.name][f.index]=(orig,style,repair)
            group[o.name]=c.name
# Scene actual ray-cast to locate occluding first hit. nearest authored polygon plane/BVH only
# within .08 world unit (edge bevel) and normal agreement; do not trust evaluated polygon IDs.
Dg=bpy.context.evaluated_depsgraph_get();bvhs={};hitcounts=Counter();mismatch=0;hits_all=0;all_samples=0
cam=bpy.data.objects[args.camera];matrix=cam.matrix_world;origin=matrix.translation;rot=matrix.to_quaternion()
# view_frame uses scene render aspect. Temporarily override and restore exactly for sampling.
orig_size=(S.render.resolution_x,S.render.resolution_y)
S.render.resolution_x=args.width;S.render.resolution_y=args.height
corners=cam.data.view_frame(scene=S);S.render.resolution_x,S.render.resolution_y=orig_size
minx=min(p.x for p in corners);maxx=max(p.x for p in corners);miny=min(p.y for p in corners);maxy=max(p.y for p in corners);z=sum(p.z for p in corners)/4
shift=args.step//2
for v in range(shift,args.height,args.step):
    yy=maxy-(maxy-miny)*(v+.5)/args.height
    for u in range(shift,args.width,args.step):
        xx=minx+(maxx-minx)*(u+.5)/args.width
        direction=rot@Vector((xx,yy,z)).normalized();all_samples+=1
        ok,loc,normal,eval_idx,obj,matrixhit=S.ray_cast(Dg,origin,direction,distance=cam.data.clip_end)
        if not ok:continue
        hits_all+=1
        # observed baseline pixel luma: exclude black cavity and bright practical/sky; prefer broad midtone surfaces.
        val=LUMA['values'][(v-shift)//args.step][(u-shift)//args.step]
        if not 12.0<=val<=105.0:continue;obj=obj.original if obj.is_evaluated else obj
        if obj.name not in buckets:continue
        if obj.name not in bvhs:
            me=obj.data;verts=[v.co.copy() for v in me.vertices];polys=[tuple(p.vertices) for p in me.polygons]
            bvhs[obj.name]=BVHTree.FromPolygons(verts,polys,all_triangles=False)
        inv=obj.matrix_world.inverted();near,nn,idx,dist=bvhs[obj.name].find_nearest(inv@loc)
        if idx is None or idx not in buckets[obj.name]:continue
        f=obj.data.polygons[idx]
        if (obj.matrix_world@near-loc).length>.08 or world_normal(obj,f).dot(normal.normalized())<.80:
            mismatch+=1;continue
        hitcounts[(obj.name,idx)]+=1
# choose dominant contiguous existing repair faces, not full concrete. Scope cap via observed hit support,
# independent max 14% of all camera sample rays. One face can be refused if it exceeds dose cap.

total=sum(hitcounts.values());chosen=defaultdict(list);rank=sorted(hitcounts.items(),key=lambda t:(-t[1],t[0]))
totals={True:0,False:0}
for (name,idx),count in rank:totals[buckets[name][idx][2]]+=count
budgets={True:min(math.ceil(totals[True]*args.dose),math.ceil(all_samples*.04)),
         False:min(math.ceil(totals[False]*args.tone_dose),math.ceil(all_samples*.20))}
cover={True:0,False:0}
for (name,idx),count in rank:
    if count<3:continue
    orig,style,repair=buckets[name][idx]
    if cover[repair]+count>budgets[repair]:continue
    chosen[name].append((idx,orig,style,count,repair));cover[repair]+=count
plan={'scope':'Native camera visible midtone fields only: scuffed cement local repair; exact rough concrete WALL scan larger selected fields. Nearest original face .08 world-unit/normal>.8.',
      'input_sha256':digest(SRC),'camera':cam.name,'raster':[args.width,args.height],'step':args.step,'sample_rays':all_samples,
      'solid_hits':hits_all,'eligible_visible_hits':{str(k):v for k,v in totals.items()},'unambiguous_face_mapping_rejects':mismatch,
      'dose_budget_hits':{str(k):v for k,v in budgets.items()},'selected_sample_hits':{str(k):v for k,v in cover.items()},
      'baseline_luma_sample_range':[12,105],
      'candidate_faces':[[name,int(idx),int(count),bool(buckets[name][idx][2])] for (name,idx),count in rank],
      'selected_faces':[[name,int(idx),orig.name,style,int(count),bool(repair)] for name,parts in chosen.items() for idx,orig,style,count,repair in parts]}
json.dump(plan,open(D/'visible_repair_plan.json','w'),indent=2)
print('VISIBLE_AND_TONE_PLAN',all_samples,totals,budgets,cover,len(chosen),flush=True)
if args.measure_only:
    print('MEASURE_ONLY_NO_SAVE',flush=True);raise SystemExit(0)
assert total>0 and sum(cover.values())>=3 and chosen,'No measurable visible eligible repair face within dose cap; no new model'
imgs={}
for role,k in [('diff','sRGB'),('nor_gl','Non-Color'),('rough','Non-Color')]:
    info=receipt['roles'][role];p=RAW/info['file'];assert p.stat().st_size==info['bytes'] and digest(p)==info['sha256']
    img=bpy.data.images.load(str(p),check_existing=False);img.name='CC0 Scuffed Cement 2K '+role;img.colorspace_settings.name=k
    assert tuple(img.size)==(2048,2048)
    img.pack();assert img.packed_file and img.packed_file.size==info['bytes']
    imgs[role]=img


for role,k in [('diff','sRGB'),('nor_gl','Non-Color'),('rough','Non-Color')]:
    info=wall_receipt['roles'][role];p=WALL/info['file'];assert p.stat().st_size==info['bytes'] and digest(p)==info['sha256']
    img=bpy.data.images.load(str(p),check_existing=False);img.name='CC0 Rough Concrete WALL 2K '+role;img.colorspace_settings.name=k
    assert tuple(img.size)==(2048,2048)
    img.pack();assert img.packed_file and img.packed_file.size==info['bytes']
    wall_imgs[role]=img
selection=[];areas={}
for name,parts in sorted(chosen.items()):
    o=bpy.data.objects[name]
    if any(t[4] for t in parts):uv_layer(o)
    if any(not t[4] for t in parts):uv_layer(o,UV_WALL,WALL_TILE)
    m=o.data;slotmap={}
    for idx,orig,style,count,repair in parts:
        key=(orig.name,style)
        if key not in slotmap:
            cl=clone(orig,style) if repair else tone_clone(orig,style);m.materials.append(cl);slotmap[key]=len(m.materials)-1
        f=m.polygons[idx];f.material_index=slotmap[key]
        areas[group[o.name]]=areas.get(group[o.name],0)+float(f.area)
    selection.append({'object':o.name,'collection':group[o.name],'faces':len(parts),'sample_hits':sum(p[3] for p in parts),'material_roles':sorted([list(k) for k in slotmap])})
bpy.context.view_layer.update();new_fp=scene_fingerprint()
assert old_fp==new_fp,('unexpected geometry/light/camera or original UV difference',old_fp,new_fp)
assert len(selection)>0
# All source images are packed before the save. Preserve camera/lights/geometry precisely.
report={'status':'ACTUAL_MATERIAL_ONLY_MODEL_NOT_ART_NOT_AAA','source_model_sha256':digest(SRC),'native_visible_plan_sha256':digest(D/'visible_repair_plan.json'),'geometry_originalUV_worldTransforms_cameraLights_fingerprint':old_fp,'after':new_fp,'same':True,'tile_m':TILE,'source_role_receipt':receipt,'wall_source_role_receipt':wall_receipt,'wall_tile_m':WALL_TILE,'selected_objects':len(selection),'selected_faces':sum(q['faces'] for q in selection),'original_local_face_area_by_collection':areas,'clones':{str(k):m.name for k,m in clones.items()},'scope':selection,'AO':'absent, not synthesized','packed':{k:im.packed_file.size for k,im in imgs.items()},'packed_wall':{k:im.packed_file.size for k,im in wall_imgs.items()},'color_response':'Exact scuffed source local repair only; broader measured midtone selected surfaces use actual CC0 rough concrete wall (1.2m). Ash sat.48/value.92/.75 blend; warm sat.72/value.72/.68 blend; actual roughness .48 blend; restrained GL normal .28/.23 layering existing bump. No floor scan on broad cast.'}
json.dump(report,open(D/'visible_repair_material_receipt.json','w'),indent=2)
S['material_R4']='Localized CC0 scuffed cement repair and actual rough concrete wall on measured visible fields; preserved original geometry, UV, lights/camera. Experimental only.'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
print('VISIBLE_WALL_REPAIR_MODEL_SAVED',len(selection),report['selected_faces'],old_fp,flush=True)
