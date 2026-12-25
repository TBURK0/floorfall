"""Static Floorfall service span R2: physically seated joint faces and localized source oxide.
Pure source on import/proof; no render or project changes. Exact R1B cameras remain in review harness.
"""
from pathlib import Path
import runpy,json,hashlib,itertools,struct,math
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
R1=ROOT/'floorfall_cloud_r12_service_span_r1b_uv';REVIEW=ROOT/'floorfall_cloud_r12_service_span_review_r1';ACT=REVIEW/'actual_20261225T093408Z_6556fc97-5a2f-4fb2-8cc6-b4620e7d6024'
PINS={R1/'service_span.py':'2810c6d66310cad4997aa4547ce4f08556cc6973d845a4ac4c6a97ed107958f6',R1/'SOURCE_GEOMETRY_RECEIPT.json':'6ef5edaa75fae13e0e1dac2997c0eaa245ddcabb367cc6acc3ed023515bb324c',R1/'README.md':'4f805df22d77f51b004f9238f0898198f269f77140ebc0f36437537ec1421626',REVIEW/'review_service_span.py':'372be67aaff628f629b7f314bfe6f855cba7e60449744dfbd2030916a9e23b5f',REVIEW/'SOURCE_PLAN.json':'558014479417176d945d0fcbfac24c6d24ca04e0410621fce7b49d0eacfc649f',ACT/'ACTUAL_RENDER_RECEIPT.json':'470c539a927c7ff3138758994f047126dbeb0fd48b18b94629b18d48cf62feae',ACT/'ACTUAL_SOURCE_AND_STAGE.json':'fa3227e6e8c7c9eab8426dc7b0d792396a3a5935e7a0b075c27aabea29c13fbd',ACT/'service_span_editable.blend':'35f8e2946ea1b60cc5aa8fed549292ed04b44698a68dc0a13459faf94761fe21',ACT/'span_hero.png':'4acc447269a351bcc75e346f8eff1ee251a09f7e7f52d3806d868f193adb69b1',ACT/'span_grazing.png':'ec3d2c8bc78820c8ccdcc2f27714beb6f86952bd601b7dd16e231f3b2ab72843'}
ORIGIN=(3.37,0.,0.);INSET=.0015
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def prior():
 for p,h in PINS.items():assert sha(p)==h,p
 m=runpy.run_path(str(R1/'service_span.py'));assert json.loads(json.dumps(m['proof']()))==json.loads((R1/'SOURCE_GEOMETRY_RECEIPT.json').read_text())
 return m
def generate(m=None):
 m=m or prior();parts,hosts,seats=m['generate']()
 changes={}
 for n,q in parts.items():
  b=q['bounds'];ids=[]
  # Inner web seats remain physically inside distinct outer flange envelope.
  if '_beam_shoe_'in n:ids=[1,4]
  elif n.startswith('longitudinal_web_'):ids=[1,2,4,5]
  elif n.startswith('toe_angle_'):ids=[1,4]
  # Top control crossing below bearing bar top, physically continuous interior overlap.
  elif n.startswith('grate_long_control_'):ids=[1,4,5]
  # End caps seat inside post; upper rail top slightly below post top.
  elif n.startswith('guard_horizontal_'):ids=[1,4]+([5]if n.endswith('_2')else[])
  if ids:
   before=list(b)
   for i in ids:b[i]+=INSET if i<3 else -INSET
   assert all(b[i]<b[i+3]for i in range(3));changes[n]={'before':before,'after':list(b),'inset_faces':ids}
 return parts,hosts,seats,changes
def f32(v):return struct.unpack('<f',struct.pack('<f',v))[0]
def allbounds(parts,hosts,actual_f32=False):
 rows={**{n:q['bounds']for n,q in parts.items()},**hosts}
 if not actual_f32:return rows
 r={}
 for n,b in rows.items():
  vs=prior_world(b)
  r[n]=[min(v[i]for v in vs)for i in range(3)]+[max(v[i]for v in vs)for i in range(3)]
 return r
def prior_world(b):
 return [(f32(ORIGIN[0]+x),f32(-y),f32(z))for x in(b[0],b[3])for y in(b[1],b[4])for z in(b[2],b[5])]
def coplanar(rows):
 out=[]
 for (a,A),(b,B)in itertools.combinations(rows.items(),2):
  for i in range(3):
   overlap=[min(A[j+3],B[j+3])-max(A[j],B[j])for j in range(3)if j!=i]
   if min(overlap)<=1e-6:continue
   for s in(0,3):
    if abs(A[i+s]-B[i+s])<2e-6:out.append((a,b,i+s,overlap[0]*overlap[1]))
 return out
def projected_union(parts):
 rect=[]
 for q in parts.values():
  b=q['bounds'];x0=max(-.7,b[0]);x1=min(.7,b[3]);y0=max(0,b[1]);y1=min(5.6,b[4])
  if x1>x0 and y1>y0:rect.append((x0,x1,y0,y1))
 xs=sorted(set(x for r in rect for x in r[:2]));area=0.
 for a,b in zip(xs,xs[1:]):
  ys=sorted((r[2],r[3])for r in rect if r[0]<b and r[1]>a)
  if not ys:continue
  lo,hi=ys[0];le=0.
  for y0,y1 in ys[1:]:
   if y0>hi:le+=hi-lo;lo,hi=y0,y1
   else:hi=max(hi,y1)
  area+=(b-a)*(le+hi-lo)
 return area/(1.4*5.6)
def mask_rules(n,b,origin=ORIGIN):
 # Actual local physical interfaces, mapped into world-axis position.
 # rule: (axis, actual world center, inner full radius, outer zero radius, max weight, cause)
 r=[]
 def one(i,pos,inner,outer,weight,cause):
  q=(origin[0]+pos if i==0 else origin[1]-pos if i==1 else origin[2]+pos)
  assert inner<outer and 0<weight<=1
  r.append((i,q,inner,outer,weight,cause))
 def ends(i,inner,outer,w,cause):
  one(i,b[i],inner,outer,w,cause);one(i,b[i+3],inner,outer,w,cause)
 if 'bearing_plate'in n:
  one(2,b[2],.025,.095,.90,'lower water runoff and receiver lip')
  for x in(-.47,.47):one(0,x,.025,.075,.38,'small shoe/repair seam')
 elif n.startswith('longitudinal_web_'):
  ends(1,.035,.26,.9,'bearing shoe end joint');ends(2,.009,.034,.66,'web to flange seated edge')
 elif n.startswith('transverse_tie_'):
  ends(0,.025,.14,.9,'tie to web weld seat')
 elif n.startswith('toe_angle_'):
  one(2,b[2],.008,.036,.78,'lower toe drainage edge');ends(1,.02,.19,.8,'end seat')
 elif n.startswith('guard_post_'):
  one(2,b[2],.035,.18,.9,'post foot runoff');one(2,b[5],.006,.05,.55,'top rail joint')
  for z in(7.09,7.44):one(2,z,.008,.045,.46,'rail-post seat')
 elif n=='utility_tray_upright_S':ends(2,.025,.14,.9,'tray end clamp root')
 elif n=='conduit_case_run':
  ends(1,.045,.25,.9,'end clamp connection')
  for y in(.35,1.40,2.70,3.98,5.24):one(1,y,.012,.07,.62,'conduit clamp water edge')
 elif n.startswith('conduit_standoff_'):ends(0,.008,.035,.80,'small connector edge')
 else:raise AssertionError(n)
 return r
def mask_at(r,v):
 def smooth(t):return t*t*(3-2*t)
 return max(w*(1-smooth(min(1.,max(0.,(abs(v[i]-p)-a)/(b-a)))))for i,p,a,b,w,c in r)
def sampled_area(parts):
 total=weighted=0.;rows={}
 for n,q in parts.items():
  if q['material']!='oxide':continue
  b=q['bounds'];r=mask_rules(n,b);s=a=0.
  for i in range(3):
   axes=[j for j in range(3)if j!=i];area=(b[axes[0]+3]-b[axes[0]])*(b[axes[1]+3]-b[axes[1]])
   for side in(0,3):
    a+=area
    for j in range(16):
     for k in range(16):
      p=list(b[:3]);p[i]=b[i+side]
      for ax,ii in zip(axes,(j,k)):p[ax]=b[ax]+(b[ax+3]-b[ax])*(ii+.5)/16.
      v=(ORIGIN[0]+p[0],-p[1],p[2]);s+=area/256*mask_at(r,v)
  rows[n]={'surface_area_m2':a,'weighted_raw_oxide_fraction_source_quadrature':s/a,'rules':r};total+=a;weighted+=s
 return {'old_raw_oxide_part_surface_m2':total,'new_source_weighted_raw_oxide_area_fraction':weighted/total,'individual':rows,'scope':'deterministic source 16x16 midpoint quadrature per face; not actual visible pixel fraction'}
def proof():
 m=prior();old,hosts0,seats0=m['generate']();parts,hosts,seats,changes=generate(m)
 assert hosts==hosts0 and seats==seats0 and set(parts)==set(old) and len(changes)==18 and sum(len(x['inset_faces'])for x in changes.values())==46
 assert all(q['material']==old[n]['material']and q['tris']==old[n]['tris']for n,q in parts.items())
 oldrows=allbounds(old,hosts);oldh=coplanar(oldrows);assert len(oldh)==296 and abs(sum(x[3]for x in oldh)-1.697048)<1e-9
 rows=allbounds(parts,hosts);f32rows=allbounds(parts,hosts,True);assert not coplanar(rows)and not coplanar(f32rows)
 fmin=min(min(m['intersect'](f32rows[a],f32rows[b]))for a,b in seats);assert fmin>.0049
 assert all(min(m['intersect'](rows[a],rows[b]))>0 for a,b in seats)
 original_uv=m['check_source_uv'](parts,m['exact_inputs']())
 prev=m['proof']();coverage=projected_union(parts)
 assert coverage<=prev['exact_downward_rectangle_union_coverage_full_1p4m_span']+1e-12 and coverage<.65
 for route in (prev['street_clear_prism_m'],prev['T_route_prism_m']):assert not any(min(m['intersect'](b,route))>1e-6 for n,b in f32rows.items()if n in parts)
 # Source walk height, guard width, rail maximum, span member thickness and underside unchanged.
 for k in('grate_bearing_bar_00','guard_post_0_0','guard_post_1_0','conduit_case_run'):assert parts[k]==old[k]
 assert max(q['bounds'][5]for q in parts.values())==7.8
 masks=sampled_area(parts);assert 0<masks['new_source_weighted_raw_oxide_area_fraction']<.45
 return {'state':'SOURCE_ONLY_SERVICE_SPAN_R2_PHYSICAL_JOINT_AND_LOCAL_COATING_NOT_ACTUAL_NOT_NATIVE_NOT_AAA','source_sha256':sha(Path(__file__)),'exact_prior_pins':{str(p.relative_to(ROOT)):v for p,v in PINS.items()},'prior_known_defect_same_facing_pairs':len(oldh),'prior_known_defect_overlap_m2':sum(x[3]for x in oldh),'new_same_facing_pairs':0,'new_F32_world_same_facing_pairs':0,'faces_inset_m':INSET,'changed_parts':changes,'unchanged_parts':len(parts)-len(changes),'unchanged_roles_and_triangles':True,'parts':len(parts),'triangles':sum(q['tris']for q in parts.values()),'sample_hosts_unchanged':hosts,'source_contact_count':len(seats),'minimum_F32_source_seat_m':fmin,'source_signed_UV':original_uv,'same_open_grate_top_and_guard_width':True,'original_downward_coverage':prev['exact_downward_rectangle_union_coverage_full_1p4m_span'],'new_downward_coverage':coverage,'coverage_not_increased':True,'no_source_protected_route_intrusion':True,'local_raw_source_oxide_masks':masks,'coating_linear_base':[.16,.19,.18,1.],'coating_roughness':.68,'coating_metallic':.32,'normal_neutral':[.5,.5,1.,1.],'same_CC0_raw_roles_no_new_maps':True,'no_actual_review_or_game_integration':True}
def build_bpy(scene,origin=ORIGIN):
 # Exact original static mesh/UV builder with measured face inset geometry only.
 import bpy
 assert tuple(origin)==ORIGIN
 m=prior();parts,hosts,seats,changes=generate(m);g=m['build_bpy'].__globals__
 g['generate']=lambda:(parts,hosts,seats)
 coll=m['build_bpy'](scene,origin)
 original=bpy.data.materials['Crossover CC0 oxidized steel']
 for ob in coll.objects:
  q=parts[ob.name]
  if q['material']!='oxide':continue
  mat=original.copy();mat.name='R2 seated coating '+ob.name;ob.data.materials[0]=mat
  nt=mat.node_tree;n=nt.nodes;l=nt.links;bs=n.get('Principled BSDF')
  normal=bs.inputs['Normal'].links[0].from_node
  sockets=[bs.inputs['Base Color'],bs.inputs['Roughness'],bs.inputs['Metallic'],normal.inputs['Color']]
  raw=[s.links[0].from_socket for s in sockets];assert all(s.node.type=='TEX_IMAGE'for s in raw)
  geom=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');l.new(geom.outputs['Position'],sep.inputs['Vector'])
  rule_masks=[]
  for i,p,a,b,w,cause in mask_rules(ob.name,q['bounds']):
   sub=n.new('ShaderNodeMath');sub.operation='SUBTRACT';l.new(sep.outputs[i],sub.inputs[0]);sub.inputs[1].default_value=p
   dist=n.new('ShaderNodeMath');dist.operation='ABSOLUTE';l.new(sub.outputs[0],dist.inputs[0])
   ramp=n.new('ShaderNodeMapRange');ramp.interpolation_type='SMOOTHSTEP';ramp.clamp=True;l.new(dist.outputs[0],ramp.inputs['Value']);ramp.inputs['From Min'].default_value=a;ramp.inputs['From Max'].default_value=b;ramp.inputs['To Min'].default_value=w;ramp.inputs['To Max'].default_value=0.
   ramp.label=cause;rule_masks.append(ramp.outputs['Result'])
  mask=rule_masks[0]
  for other in rule_masks[1:]:
   mx=n.new('ShaderNodeMath');mx.operation='MAXIMUM';l.new(mask,mx.inputs[0]);l.new(other,mx.inputs[1]);mask=mx.outputs[0]
  mask.node.name='R2_SHARED_PHYSICAL_JOINT_WEATHER_MASK'
  values=((.16,.19,.18,1.),(.68,.68,.68,1.),(.32,.32,.32,1.),(.5,.5,1.,1.))
  for dst,rawsock,val,label in zip(sockets,raw,values,('diff','rough','metal','nor_gl')):
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.name='R2_joint_coating_'+label;l.new(mask,mix.inputs[0]);mix.inputs[1].default_value=val;l.new(rawsock,mix.inputs[2]);l.new(mix.outputs['Color'],dst)
 return coll
if __name__=='__main__':
 import sys
 assert sys.argv[1:]==['--proof'];print(json.dumps(proof(),indent=2,sort_keys=True))
