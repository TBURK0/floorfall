"""Editable Blender adapter. Creates one chosen source collection, no render/export/save."""
from pathlib import Path
import sys,json,zipfile,hashlib,os
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from ivy_source_r3 import build,atlas,ATLAS,MAN,H,rotate_180_variant
import bpy
def image_materials():
    regs,deps,proof=atlas();cache=P/'bound_atlas_original'
    if cache.exists():assert cache.is_dir() and not cache.is_symlink()
    else:cache.mkdir()
    archive=ATLAS/json.loads(MAN.read_bytes())['archive']['path']
    with zipfile.ZipFile(archive)as z:
        images={}
        for role,row in deps.items():
            name=row['archive_member'];assert '/'not in name and '\\'not in name
            dst=cache/name
            if os.path.lexists(dst):assert dst.is_file()and not dst.is_symlink()and H(dst)==row['sha256']and dst.stat().st_size==row['bytes']
            else:
                b=z.read(name);assert hashlib.sha256(b).hexdigest()==row['sha256']and len(b)==row['bytes']
                with dst.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
            im=bpy.data.images.load(str(dst),check_existing=True);im.colorspace_settings.name='sRGB' if role=='Color'else'Non-Color'
            assert tuple(im.size)==(2048,2048)
            images[role]=im
    m=bpy.data.materials.new('R12_IVY_EXACT_CC0_LEAF_SEPARATE_OPACITY');m.use_nodes=True
    if hasattr(m,'surface_render_method'):m.surface_render_method='DITHERED'
    m.use_backface_culling=False
    n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF');out=n.get('Material Output')
    bs.inputs['Metallic'].default_value=0.;bs.inputs['Emission Strength'].default_value=0.
    uv=n.new('ShaderNodeUVMap');uv.uv_map='Ivy_Atlas_UV'
    tex={}
    for role,im in images.items():
        tx=n.new('ShaderNodeTexImage');tx.name='Exact source '+role;tx.image=im;tx.extension='CLIP';tx.interpolation='Linear';l.new(uv.outputs['UV'],tx.inputs['Vector']);tex[role]=tx
    l.new(tex['Color'].outputs['Color'],bs.inputs['Base Color'])
    l.new(tex['Roughness'].outputs['Color'],bs.inputs['Roughness'])
    nm=n.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map='Ivy_Atlas_UV';nm.inputs['Strength'].default_value=.75
    l.new(tex['NormalGL'].outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
    # Separate grayscale opacity; >=128/255 mask after linear sampling, never Color alpha.
    cutoff=n.new('ShaderNodeMath');cutoff.operation='GREATER_THAN';cutoff.inputs[1].default_value=127.5/255
    l.new(tex['Opacity'].outputs['Color'],cutoff.inputs[0])
    transparent=n.new('ShaderNodeBsdfTransparent');mix=n.new('ShaderNodeMixShader')
    l.new(cutoff.outputs['Value'],mix.inputs[0]);l.new(transparent.outputs[0],mix.inputs[1]);l.new(bs.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
    return m
def stem_material(name,dark,light):
    m=bpy.data.materials.new('R12_IVY_'+name);m.use_nodes=True;m.diffuse_color=(*light,1.)
    n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');b.inputs['Metallic'].default_value=0.;b.inputs['Roughness'].default_value=.83;b.inputs['Emission Strength'].default_value=0.
    tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=85;noise.inputs['Detail'].default_value=2.2;l.new(tc.outputs['Object'],noise.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*dark,1.);r.color_ramp.elements[1].color=(*light,1.);l.new(noise.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.00035;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],b.inputs['Normal'])
    return m
def create_collection(variant,translation=(0,0,0),rotate_wall_180=False):
    variants,proof=build();assert variant in variants
    meshes,receipt=variants[variant]
    if rotate_wall_180:meshes,receipt=rotate_180_variant(meshes,receipt)
    label='R12_IVY_SOURCE_ONLY_'+variant+('_ROT180'if rotate_wall_180 else'');assert bpy.data.collections.get(label)is None
    mats={'ivy_leaf_atlas':image_materials(),'ivy_woody_stem':stem_material('woody_stem',(.043,.027,.017),(.115,.087,.044)),'ivy_aerial_root':stem_material('aerial_root',(.036,.023,.014),(.084,.059,.025)),'ivy_petiole':stem_material('petiole',(.034,.052,.017),(.125,.169,.044))}
    c=bpy.data.collections.new(label);bpy.context.scene.collection.children.link(c)
    for m in meshes:
        me=bpy.data.meshes.new(m.name);me.from_pydata(m.vertices,[],m.triangles);me.update()
        assert len(me.vertices)==len(m.vertices)and len(me.polygons)==len(m.triangles)
        ob=bpy.data.objects.new(m.name,me);ob.location=translation;c.objects.link(ob);me.materials.append(mats[m.role])
        uv=me.uv_layers.new(name='Ivy_Atlas_UV'if m.role=='ivy_leaf_atlas'else'Ivy_Metric_Source_UV')
        for p in me.polygons:
            assert tuple(p.vertices)==m.triangles[p.index];p.use_smooth=True
            for j,k in enumerate(p.loop_indices):uv.data[k].uv=m.uv[p.index][j]
        ob['source_no_collision_intent']=True;ob['native_art_and_real_host_pending']=True
        if 'parent'in m.attachment:ob['source_attachment_parent']=m.attachment['parent']
    c['nominal_clear_walkway_m']=receipt['nominal_clear_walkway_m'];c['source_only_not_native_not_art']=True
    return c
if __name__=='__main__':
    assert '--ivy-variant'in sys.argv;v=sys.argv[sys.argv.index('--ivy-variant')+1]
    c=create_collection(v,rotate_wall_180='--rotate-wall-180'in sys.argv);print('CREATED EDITABLE IVY SOURCE COLLECTION ONLY',c.name)
