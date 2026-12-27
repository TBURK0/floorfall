"""Actual source exact old Gateway role graph reuse + new official CC0 bag graph only."""
from pathlib import Path
import hashlib
import bpy
def sha(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def bag_material(rec,oldimages):
 src=rec/'materials/raw/Floorfall_Trashbag_PolyHaven_Official2K_CC0_Source/textures'
 m=bpy.data.materials.new('GatewaySalvageR1_CC0_Trashbag');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear()
 img=bpy.data.images['E6 official trashbag diff'];assert oldimages[img.name]['sha256']=='aec8e973460c58a9de52e42ea6e2f80565cc16cb38a487e4f2e2e0fd32a710a8' and tuple(img.size)==(2048,2048) and img.colorspace_settings.name=='sRGB'
 imgs={'diff':img}
 for k,fn,hash0 in [('normal','trashbag_nor_gl_2k.jpg','7d7893ef3143770e9da25c80debccf6ea6ad913be78beef5df9c861bb94afa85'),('arm','trashbag_arm_2k.jpg','2a8274fd1f48ec230a5a7125c9840073b983c70bdc6cc90b456d9c68f27023bf')]:
  p=src/fn;assert sha(p)==hash0;im=bpy.data.images.load(str(p),check_existing=False);im.name='GatewaySalvageR1_CC0_Trashbag_'+k;im.colorspace_settings.name='Non-Color';assert tuple(im.size)==(2048,2048)and im.has_data;imgs[k]=im
 def node(t,name):
  a=n.new(t);a.name=name;a.label=name;return a
 uv=node('ShaderNodeUVMap','Exact native donor UV');uv.uv_map='ScanMetricPBR';tex={}
 for k,im in imgs.items():
  t=node('ShaderNodeTexImage','Official CC0 '+k);t.image=im;t.extension='EXTEND';l.new(uv.outputs['UV'],t.inputs['Vector']);tex[k]=t
 bs=node('ShaderNodeBsdfPrincipled','Native plastic response');bs.inputs['Metallic'].default_value=0.;bs.inputs['Emission Strength'].default_value=0.
 l.new(tex['diff'].outputs['Color'],bs.inputs['Base Color'])
 nm=node('ShaderNodeNormalMap','Native tangent +Y');nm.uv_map='ScanMetricPBR';nm.inputs['Strength'].default_value=1.;l.new(tex['normal'].outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
 sep=node('ShaderNodeSeparateColor','glTF ARM channels');sep.mode='RGB';l.new(tex['arm'].outputs['Color'],sep.inputs['Color']);l.new(sep.outputs['Green'],bs.inputs['Roughness'])
 # glTF source metallicFactor=0, R AO available but not applied as false diffuse or emission.
 out=node('ShaderNodeOutputMaterial','Output');l.new(bs.outputs['BSDF'],out.inputs['Surface'])
 return m
def role_material(name,role,bag):
 if role=='trashbag_cc0':return bag
 if role=='rust_frame':return bpy.data.materials['GatewayR4Mat_WestPlant__rust_frame']
 if role=='sheet_worn':return bpy.data.materials['GatewayR4Mat_Terminal_Hood__sheet_worn']
 if role=='sheet_rust':return bpy.data.materials['GatewayR4Mat_TerminalDogleg__sheet_rust' if 'Terminal' in name else 'GatewayR4Mat_WestPlant__sheet_rust']
 if role=='moss_dark':return bpy.data.materials['GatewayR4Mat_WestProcessStack__moss_dark']
 raise AssertionError((name,role))
