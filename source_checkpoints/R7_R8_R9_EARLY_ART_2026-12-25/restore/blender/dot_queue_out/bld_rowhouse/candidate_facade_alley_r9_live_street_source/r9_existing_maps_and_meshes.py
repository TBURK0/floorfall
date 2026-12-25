"""R8 source-only early diagnostic helpers: exact existing local map roles, no export/native claim."""
import bpy,numpy as np,hashlib
from pathlib import Path
from mathutils import Vector
EXTRA={'BladeCinder','BladeBoardRegistry','CC0_UtilityBox_OriginalAtlas_1K_ONLY'}|{'CC0Refuse_'+n for n in ('wooden_crate_01','trashbag','cardboard_box_01','can_rusted')}
def extra_material(role,plan,ROOT,plain_local,file_rec):
 cfg=plan['additional_1k_roles'][role];m=bpy.data.materials.new(role);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');nodes={};uv=nt.nodes.new('ShaderNodeUVMap');uv.uv_map='SourceAtlasPBR'
 for ch,row in cfg['maps'].items():
  f=plain_local(ROOT/row['path']);assert file_rec(f)=={k:row[k]for k in ('sha256','bytes')};tx=nt.nodes.new('ShaderNodeTexImage');im=bpy.data.images.load(str(f),check_existing=True);assert im.source=='FILE'and im.packed_file is None and list(im.size)==[1024,1024];im.colorspace_settings.name='sRGB'if ch=='albedo'else'Non-Color';tx.image=im;tx.extension='EXTEND';nt.links.new(uv.outputs['UV'],tx.inputs['Vector']);nodes[ch]=tx
 nt.links.new(nodes['albedo'].outputs['Color'],bs.inputs['Base Color']);nm=nt.nodes.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.inputs['Strength'].default_value=1.;nt.links.new(nodes['normal_gl'].outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
 if 'arm'in nodes:
  sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(nodes['arm'].outputs['Color'],sep.inputs['Color']);nt.links.new(sep.outputs['Green'],bs.inputs['Roughness']);factor=cfg.get('metallic_factor',1.);assert factor in (0.,1.);bs.inputs['Metallic'].default_value=0. if factor==0. else 1.
  if factor==1.:nt.links.new(sep.outputs['Blue'],bs.inputs['Metallic'])
 else:
  for ch,slot in [('roughness','Roughness'),('metalness','Metallic')]:nt.links.new(nodes[ch].outputs['Color'],bs.inputs[slot])
 return m

def extra_links(mat,role,plan,ROOT,plain_local,file_rec):
 cfg=plan['additional_1k_roles'][role];nt=mat.node_tree;nodes=[n for n in nt.nodes if n.type=='TEX_IMAGE'];assert len(nodes)==len(cfg['maps']);rows={};bs=nt.nodes.get('Principled BSDF')
 for ch,row in cfg['maps'].items():
  f=plain_local(ROOT/row['path']);n=next(t for t in nodes if Path(t.image.filepath)==f);assert n.extension=='EXTEND'and n.projection=='FLAT'and len(n.inputs['Vector'].links)==1 and n.inputs['Vector'].links[0].from_node.uv_map=='SourceAtlasPBR'and list(n.image.size)==[1024,1024]and file_rec(f)=={k:row[k]for k in ('sha256','bytes')};assert n.image.colorspace_settings.name==('sRGB' if ch=='albedo'else 'Non-Color');rows[ch]={'actual_path':row['path'],'sha256':row['sha256'],'dimensions':list(n.image.size),'actual_colorspace':n.image.colorspace_settings.name}
  if ch=='normal_gl':nm=bs.inputs['Normal'].links[0].from_node;assert nm.type=='NORMAL_MAP'and nm.inputs['Color'].links[0].from_node==n and nm.inputs['Strength'].default_value==1.
  elif ch=='arm':
   for slot,socket in [('Roughness','Green'),('Metallic','Blue')]:
    if slot=='Metallic' and cfg.get('metallic_factor',1.)==0.:assert not bs.inputs[slot].is_linked and bs.inputs[slot].default_value==0.;continue
    z=bs.inputs[slot].links[0];assert z.from_socket.name==socket and z.from_node.type=='SEPARATE_COLOR'and z.from_node.inputs['Color'].links[0].from_node==n
  else:assert bs.inputs[{'albedo':'Base Color','roughness':'Roughness','metalness':'Metallic'}[ch]].links[0].from_node==n
 return rows

def check_additional_pixels(plan,ROOT,plain_local,file_rec,decode):
 out={}
 for role,cfg in plan['additional_1k_roles'].items():
  for ch,row in cfg['maps'].items():
   f=plain_local(ROOT/row['path']);assert file_rec(f)=={k:row[k]for k in ('sha256','bytes')}
   if 'independent_RGB16LE_sha256'in row:
    a=decode(f,1024);hh=hashlib.sha256()
    for y in range(0,1024,16):hh.update(np.rint(a[y:y+16,:,:3].astype(float)*65535).astype('<u2').tobytes())
    assert hh.hexdigest()==row['independent_RGB16LE_sha256'];del a;out[role+'/'+ch]=hh.hexdigest()
 # Cabinet JPEG native1K original map bytes, not an authored 2K/true1K reduction.
 return out

def build_scene(reset,material,roles,source,plan,ROOT,plain_local,file_rec):
 s=reset();mats={r:material(r,1024,False)for r in roles};mats.update({r:extra_material(r,plan,ROOT,plain_local,file_rec)for r in EXTRA});obs={}
 for n,o in source.items():
  v=o['v'].astype(np.float32);f=o['f'];me=bpy.data.meshes.new(n);me.from_pydata(v.tolist(),[],f.tolist());me.update();ob=bpy.data.objects.new(n,me);s.collection.objects.link(ob);base=o['role'];me.materials.append(mats[base]);face_roles=o.get('material_per_face');uv=me.uv_layers.new(name='SourceAtlasPBR'if base in EXTRA or base=='Shutter'else'MetricPBR');uv.active_render=True
  if face_roles:assert set(face_roles)<={base,'SteelJoint'};me.materials.append(mats['SteelJoint']);metric=me.uv_layers.new(name='MetricPBR');uv.active_render=True
  for poly in me.polygons:
   r=face_roles[poly.index]if face_roles else base;poly.material_index=int(r!=base);normal=poly.normal.normalized();ref=Vector((0,0,1))if abs(normal.z)<.88 else Vector((0,1,0));t=ref.cross(normal).normalized();b=normal.cross(t).normalized()
   for i,li in enumerate(poly.loop_indices):
    point=me.vertices[me.loops[li].vertex_index].co;phase=o.get('metric_UV_phase')
    if r in EXTRA or r=='Shutter':uv.data[li].uv=tuple(o['atlas_uv'][poly.index,i])
    else:
     per=roles[r]['metric_repeat_m'];target=metric if face_roles else uv;target.data[li].uv=(point.dot(t)/per,point.dot(b)/per)if phase is None else(point.dot(t)/per+phase[0],point.dot(b)/per+phase[1])
  if 'source_vertex_normals'in o:
   for poly in me.polygons:poly.use_smooth=True
   me.normals_split_custom_set_from_vertices(o['source_vertex_normals'])
  obs[n]=ob
 bpy.context.view_layer.update();return s,mats,obs
