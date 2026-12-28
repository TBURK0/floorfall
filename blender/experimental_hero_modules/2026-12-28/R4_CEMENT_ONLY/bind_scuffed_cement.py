"""Material-only comparison on exact Mini Alley R3. Three verified CC0 source roles.
Local repair fields only; no geometry, camera, light or compositional edits."""
import bpy, math, os, json, hashlib, struct
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
SRC=ROOT/'hero_alley_a/R3/mini_alley/Floorfall_A01_Kestrel_Mini_Alley_R3.blend'
RAW=ROOT/'r16e_material_restore/scuffed_cement_subset/verified_subset'
OUT=D/'Floorfall_Mini_Alley_R4_CementOnly.blend'
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert Path(bpy.data.filepath).resolve()==SRC.resolve()
assert digest(SRC)=='62c4afe226d22144624de616e717438d675c1a211af380b0e88bb2885caafeb4'
receipt=json.load(open(RAW/'VERIFIED_SUBSET_RECEIPT.json'))
TILE=1.6
S=bpy.context.scene;camera=S.camera.name
assert camera=='Alley eye northbound',camera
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
for role,k in [('diff','sRGB'),('nor_gl','Non-Color'),('rough','Non-Color')]:
    info=receipt['roles'][role];p=RAW/info['file'];assert p.stat().st_size==info['bytes'] and digest(p)==info['sha256']
    img=bpy.data.images.load(str(p),check_existing=False);img.name='CC0 Scuffed Cement 2K '+role;img.colorspace_settings.name=k
    assert tuple(img.size)==(2048,2048)
    img.pack();assert img.packed_file and img.packed_file.size==info['bytes']
    imgs[role]=img

UV='CC0_Cement_metric_1p6m'
def uv_layer(o):
    me=o.data
    # Existing UV layers never edited. Mesh datablocks copied only if shared.
    if me.users>1:o.data=me=me.copy()
    assert me.uv_layers.get(UV) is None
    uv=me.uv_layers.new(name=UV)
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
            uv.data[li].uv=(us*p[ui]/TILE,p[vi]/TILE)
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

selection=[];areas={}
A=bpy.data.collections['A01 | RECLAIMED SERVICE TENEMENT'];B=bpy.data.collections['HERO | Kestrel service tenement']
def world_center(o,f):
    return o.matrix_world@f.center
def world_normal(o,f):
    return (o.matrix_world.to_3x3().inverted().transposed()@f.normal).normalized()
for c in (A,B):
    for o in sorted(c.all_objects,key=lambda a:a.name):
        if o.type!='MESH' or not o.data.materials:continue
        chosen=[]
        for f in o.data.polygons:
            if f.material_index>=len(o.data.materials):continue
            orig=o.data.materials[f.material_index]
            if orig is None:continue
            p=world_center(o,f);n=world_normal(o,f)
            # Front-facing surfaces only; sign normal follows each authored facade in world.
            if c==A:
                if n.y>-.78 or not (-3.65<=p.y<=-2.9 and .4<=p.z<=8.4):continue
                if not orig.name.startswith(('01 Salt-cured cast concrete','02 Pale mineral precast panels','03 Repairs')):continue
                # continuous left doorway pier/header + one band of side-by-side precast facades;
                # preserve most upper fields and structural surroundings.
                if o.name.startswith(('Load bearing pier','Reinforced header','Window sill spandrel','Concrete lintel','Window jamb panel')) and (-4.65<=p.x<=.35 and p.z<6.5):
                    style='Ash repair' if p.z<3.9 else 'Warm wear'
                else:continue
            else:
                if n.y<.78 or not (-13.65<=p.y<=-11.5 and .6<=p.z<=10.3 and -9.8<=p.x<=-2.95):continue
                if not orig.name.startswith(('Cement | repaired precast panel','Cement | shuttered spalled grey-green','Cement | protected soot band')):continue
                if not o.name.startswith(('Structure_','Facade_','Storefront_')):continue
                # two localized stacked lower window fields and broad structural repair band.
                if o.name.startswith('Structure_') and p.z>=7.9:continue
                style='Ash repair' if orig.name.startswith('Cement | repaired') or p.z<3.5 else 'Warm wear'
            chosen.append((f.index,orig,style))
        if not chosen:continue
        uv_layer(o);m=o.data;slotmap={}
        for idx,orig,style in chosen:
            key=(orig.name,style)
            if key not in slotmap:
                cl=clone(orig,style);m.materials.append(cl);slotmap[key]=len(m.materials)-1
            f=m.polygons[idx];f.material_index=slotmap[key]
            p=world_center(o,f);areas[c.name]=areas.get(c.name,0)+float(f.area)
        selection.append({'object':o.name,'collection':c.name,'faces':len(chosen),'material_roles':sorted([list(k) for k in slotmap])})
bpy.context.view_layer.update();new_fp=scene_fingerprint()
assert old_fp==new_fp,('unexpected geometry/light/camera or original UV difference',old_fp,new_fp)
assert len(selection)>5 and set(areas)==set([A.name,B.name]),(len(selection),areas)
# All source images are packed before the save. Preserve camera/lights/geometry precisely.
report={'status':'ACTUAL_MATERIAL_ONLY_MODEL_NOT_ART_NOT_AAA','source_model_sha256':digest(SRC),'geometry_originalUV_worldTransforms_cameraLights_fingerprint':old_fp,'after':new_fp,'same':True,'tile_m':TILE,'source_role_receipt':receipt,'selected_objects':len(selection),'selected_faces':sum(q['faces'] for q in selection),'original_local_face_area_by_collection':areas,'clones':{str(k):m.name for k,m in clones.items()},'scope':selection,'AO':'absent, not synthesized','packed':{k:im.packed_file.size for k,im in imgs.items()},'color_response':'Source CC0 image Hue/Sat .66/.78, value 1.52/1.22; mix .68/.52 with existing base procedural. Source roughness .42 blend, GL normal .65 underlying original bump. Local wall repair floor-scan reuse; no wall scan claim.'}
json.dump(report,open(D/'material_r4_receipt.json','w'),indent=2)
S['material_R4']='Localized CC0 scuffed cement on selective facade faces; preserved original geometry, UV, lights/camera. Experimental only.'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
print('MATERIAL_R4_SAVED',len(selection),report['selected_faces'],old_fp,flush=True)
