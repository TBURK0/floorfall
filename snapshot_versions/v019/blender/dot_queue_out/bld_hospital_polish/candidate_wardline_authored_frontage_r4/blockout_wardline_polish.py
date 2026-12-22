"""Actual EEVEE 640x360 preview source only, no export, no native save or bitmap copies."""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;root=p.parents[2];o=p/'blockout_eevee';assert not o.exists();o.mkdir();pins=json.loads((p/'SOURCE_PINS.json').read_bytes());assert all(hashlib.sha256((root/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in pins), 'source pins changed'
a=p/'build_wardline_polish.py';g={'__file__':str(a)};exec(compile(a.read_text(encoding='utf-8'),str(a),'exec'),g);B=g['B'];rod=g['rod'];floor=g['floor'];cable=g['cable'];M=g['M'];s=g['s']
# Physically confined city context outside exact original plot. Adjacent varied masses make a near eye-level canyon.
for a,b,c,d in ((-45,45,-39,-23.78),(-46,-35.6,-23.78,22),(34.9,48,-23.78,22),(-45,48,17.8,36)):
 floor('review','Connecting genuine dark road context',a,b,c,d,0,.24,'WetAsphalt')
for i,(x,w,h,y,dep) in enumerate(((-34,13,23,-32.2,7),(-20,13.8,30,-33.0,8.6),(-4.2,17,19,-34.0,8.2),(13.8,17,28,-33.8,8.6),(30.9,15.5,35,-33.0,8.5),(-25,16,34,26.8,10),(-7.5,16,26,28.0,12),(11.6,18.4,37,27.0,11),(32,16,29,27.5,10))):
 B('review','Layered adjacent cement highrise parcel',(x,y,h*.5),(w,dep,h),'Cement005' if i%3 else 'SootCement');B('review','Context physically stepped roof shoulder',(x+.30,y+.42,h+1.6),(w*.74,dep*.70,3.2),'FadedOlivePanel');yy=y+(dep*.5 if y<0 else -dep*.5);sg=1 if y<0 else -1
 for j in range(int(h/3.84)):
  z=2.15+j*3.84
  if j%2==0:
   B('review','Context layered metal projecting balcony slab',(x,yy+sg*.42,z-1.03),(w*.83,.84,.20),'Steel')
   for xx in (x-w*.35,x+w*.35):rod('review','Actual adjacent projecting balcony knee',(xx,yy,z-1.72),(xx,yy+sg*.75,z-1.08),.057,'Steel')
  for k in range(max(2,int(w/3.0))):
   xx=x-w*.46+(k+.5)*w*.92/max(2,int(w/3.0));ww=1.25+.28*((i+j+k)%3);B('review','Neighbor actual dark inset glazing',(xx,yy+sg*.07,z),(ww,.16,1.48),'DeadHospitalGlass');B('review','Neighbor deep precast window sill',(xx,yy+sg*.19,z-.83),(ww+.18,.38,.13),'Cement007')
   if (i+j+k)%4==0:B('review','Neighbor ward-like service compressor',(xx+.29,yy+sg*.30,z-.40),(.53,.60,.43),'Panel')
# Layered actual right terminal closes R3 blank sightline. Outside exact plot x>=36.2.
for x,y,w,d,h in ((41.7,-10.8,10.8,16.3,28.2),(40.7,7.2,9.0,15.0,35.4),(45.9,-23.1,17.2,7.2,16.8)):
 B('review','Actual right terminal stepped concrete shoulder',(x,y,h*.5),(w,d,h),'SootCement' if h>30 else 'Cement005');B('review','Terminal deep offset upper mechanical shoulder',(x+1.15,y+.55,h+1.85),(w*.76,d*.79,3.7),'FadedOlivePanel');fx=x-w*.5
 for j in range(int(h/3.84)):
  z=2.12+j*3.84
  for k in range(max(2,int(d/3))):
   yy=y-d*.46+(k+.5)*d*.92/max(2,int(d/3));B('review','Terminal recessed dark bay',(fx-.055,yy,z),(.15,1.62,1.46),'DeadHospitalGlass');B('review','Terminal dark projected sill',(fx-.18,yy,z-.86),(.37,1.83,.17),'Steel')
  if j%2==0:B('review','Terminal physically braced service balcony',(fx-.28,y,z-1.11),(.62,d*.77,.18),'FadedOlivePanel')
B('review','Terminal dead healthcare navigation placard',(36.08,-10.1,7.15),(.19,3.3,1.6),'FadedRedBrown')
for j in range(3):rod('review','Terminal worn glyph mark',(35.98,-11.3,7.61-.42*j),(35.98,-8.9,7.42-.42*j),.045,'MedicalMark')
# Distant actual supported service flyover context only, not part of standalone model.
for x in (-42,-22,22,42):B('review','Actual high route over crossing column',(x,21.55,6.0),(1.54,1.55,12.0),'Cement007')
floor('review','City service flyover behind site outside actual export',-47,47,20.2,22.9,12.7,.46,'Ribbed')
for y in (20.45,22.68):rod('review','Anchored context flyover rail',(-46.7,y,13.74),(46.7,y,13.74),.068,'Steel')
for x in range(-45,46,5):
 for y in (20.45,22.68):rod('review','Actual flyover post on deck',(x,y,12.70),(x,y,13.74),.056,'Steel')
fog=bpy.data.materials.new('Far cool green gray smog');fog.use_nodes=True;t=fog.node_tree;t.nodes.clear();u=t.nodes.new('ShaderNodeOutputMaterial');v=t.nodes.new('ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=.006;v.inputs['Color'].default_value=(.38,.44,.39,1);t.links.new(v.outputs['Volume'],u.inputs['Volume']);ob=B('review','Distant bounded air perspective',(0,35,16),(95,22,34),'Dark');ob.data.materials.clear();ob.data.materials.append(fog)
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;s.render.threads_mode='FIXED';s.render.threads=2
if hasattr(s.eevee,'use_raytracing'):s.eevee.use_raytracing=True
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Muted cool overcast smog sky');s.world.use_nodes=True;b=s.world.node_tree.nodes.get('Background');b.inputs[0].default_value=(.28,.35,.35,1);b.inputs[1].default_value=.48
def area(n,pos,t,power,size,clr,rect=False):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=clr;d.shape='RECTANGLE' if rect else 'DISK';d.size=size
 if rect:d.size_y=.18
 ob=bpy.data.objects.new(n,d);s.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(t)-ob.location).to_track_quat('-Z','Y').to_euler()
area('Cool natural daylight through exterior sky slot',(-3,-23.5,29),(0,-8,2),28000,23,(.83,.92,.94));area('Actual daylight through retained upper ward oculus',(-20.0,.70,11.42),(-21,2.1,8.3),380,1.65,(.83,.94,.89))
for l in g['old_manifest']['lights']+g['lights']:
 x,y,z=l['xyz'];n=l['mesh'];t=(x,y,z-1.5);pow=165 if 'Canopy' in n else 220
 if 'Triage' in n:t=(x+.35,y+1.3,z-1.5);pow=285
 if 'Isolation' in n or 'WardSupport' in n:t=(x+.2,y-.8,z-1.5);pow=225
 if 'ApronRain' in n:t=(3.8,-22.9,-.06);pow=135
 if 'PumpServiceNew' in n:t=(15.25,11.5,-2.9);pow=190
 area(n+'_matching_visible_source',(x,y,z-.045),t,pow,.43,(1,.88,.65),True)
cam=bpy.data.cameras.new('WardlineReview');co=bpy.data.objects.new('WardlineReview',cam);s.collection.objects.link(co);s.camera=co
for name,pos,t,l in (('street_triage',(-7.3,-24.82,1.68),(0,-16.5,3.65),21),('apron_approach',(1.4,-25.0,1.72),(11.6,-17.5,2.40),23),('facade_detail',(-16.7,-20.7,2.46),(-11.4,-15.10,5.21),28),('roof_wide',(7,-24.2,47.2),(0,0.5,7.0),19),('triage_entry',(0,-14.5,1.67),(3.8,-8.1,1.70),24),('reception_close',(1.7,-12.25,1.56),(4.88,-10.25,1.17),30),('isolation_ward',(-19.8,6.9,9.35),(-28.7,10.25,8.9),23),('stair_route',(-4.6,3.6,2.0),(-.2,6.9,2.6),22),('pump_threshold',(12.1,6.85,-2.16),(15.4,11.85,-2.38),23)):
 co.location=pos;co.rotation_euler=(Vector(t)-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=l;s.render.filepath=str(o/(name+'.png'));bpy.ops.render.render(write_still=True);print('SAVED_WARDLINE_POLISH',name,flush=True)
