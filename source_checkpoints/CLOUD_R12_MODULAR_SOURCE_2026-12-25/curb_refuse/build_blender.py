"""Editable Blender source adapter; creates only named collection. No rendering or export."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from curb_refuse_source import build
import bpy
# dark RGB, light RGB, roughness low/high, metalness, bump distance. All muted, zero emission.
ROLES={
 'plastic_dark_green':((.018,.023,.020),(.060,.074,.059),.30,.65,0.,.0008),
 'plastic_charcoal':((.012,.014,.013),(.043,.047,.044),.34,.70,0.,.0008),
 'plastic_fold_dark':((.008,.010,.009),(.035,.042,.033),.34,.76,0.,.001),
 'plastic_grimed_hem':((.022,.021,.017),(.075,.068,.048),.48,.86,0.,.0015),
 'plastic_damp_fold':((.010,.012,.011),(.043,.051,.046),.18,.43,0.,.0005),
 'tie_dark':((.012,.014,.012),(.039,.046,.034),.37,.58,0.,.0004),
 'crate_faded_olive':((.045,.053,.034),(.108,.130,.072),.52,.86,0.,.0014),
 'crate_worn_corner':((.034,.037,.026),(.125,.132,.080),.45,.76,0.,.0011),
 'crate_rust_patch':((.035,.023,.015),(.129,.074,.038),.47,.84,.38,.0012),
 'cardboard_damp':((.082,.060,.037),(.237,.171,.103),.65,.92,0.,.0018),
 'paper_dirty':((.15,.14,.115),(.35,.33,.268),.65,.94,0.,.0005),
 'paper_grime_underside':((.051,.039,.024),(.143,.111,.065),.76,.96,0.,.0008),
 'paper_exposed_edge':((.105,.073,.040),(.224,.157,.086),.68,.95,0.,.001),
}
def mat(role):
    low,hi,r0,r1,metal,bump=ROLES[role]
    m=bpy.data.materials.new('R12_REFUSE__'+role);m.use_nodes=True
    m.diffuse_color=(*hi,1.)
    n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF')
    p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=(r0+r1)/2
    p.inputs['Emission Strength'].default_value=0.
    co=n.new('ShaderNodeTexCoord')
    broad=n.new('ShaderNodeTexNoise');broad.inputs['Scale'].default_value=13 if role.startswith('plastic') else 22
    broad.inputs['Detail'].default_value=3.;broad.inputs['Roughness'].default_value=.72
    l.new(co.outputs['Object'],broad.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(*low,1.)
    ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=(*hi,1.)
    l.new(broad.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs['Color'],p.inputs['Base Color'])
    rough=n.new('ShaderNodeMapRange');rough.inputs['From Min'].default_value=0.;rough.inputs['From Max'].default_value=1.;rough.inputs['To Min'].default_value=r0;rough.inputs['To Max'].default_value=r1
    l.new(broad.outputs['Fac'],rough.inputs['Value']);l.new(rough.outputs['Result'],p.inputs['Roughness'])
    fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=120 if role.startswith('plastic') else 185;fine.inputs['Detail'].default_value=2.
    l.new(co.outputs['Object'],fine.inputs['Vector'])
    relief=n.new('ShaderNodeBump');relief.inputs['Strength'].default_value=.28;relief.inputs['Distance'].default_value=bump
    l.new(fine.outputs['Fac'],relief.inputs['Height']);l.new(relief.outputs['Normal'],p.inputs['Normal'])
    return m
def create_collection():
    meshes,receipt=build()
    label='R12_CURB_REFUSE_SOURCE_ONLY'
    assert bpy.data.collections.get(label) is None,'source collection already exists; use a fresh collection or file'
    assert set(role for m in meshes for role in m.roles)<=set(ROLES)
    col=bpy.data.collections.new(label);bpy.context.scene.collection.children.link(col)
    mats={role:mat(role)for role in sorted({role for m in meshes for role in m.roles})}
    for m in meshes:
        me=bpy.data.meshes.new(m.name);me.from_pydata(m.vertices,[],m.triangles);me.update()
        assert len(me.polygons)==len(m.triangles)and len(me.vertices)==len(m.vertices)
        ob=bpy.data.objects.new(m.name,me);col.objects.link(ob)
        roles=sorted(set(m.roles))
        for role in roles:me.materials.append(mats[role])
        uv=me.uv_layers.new(name='Source metric proof UV')
        for i,p in enumerate(me.polygons):
            assert tuple(p.vertices)==m.triangles[i]
            p.material_index=roles.index(m.roles[i])
            p.use_smooth=m.name.startswith('bag_') and 'tail'not in m.name
            for j,k in enumerate(p.loop_indices):uv.data[k].uv=m.uv[i][j]
        ob['source_only']=True;ob['material_bake_and_native_pending']=True
        if m.parent:ob['source_seat_parent']=m.parent
    col['source_only_no_art_or_native']=True
    col['walkway_clear_m']=receipt['clear_walkway_m']
    col['scale']='meter'
    return col
if __name__=='__main__':
    c=create_collection();print('CREATED EDITABLE SOURCE COLLECTION ONLY',c.name)
