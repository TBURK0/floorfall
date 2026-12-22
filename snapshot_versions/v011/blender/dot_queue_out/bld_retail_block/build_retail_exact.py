import bpy,math,random,shutil,json,os,hashlib
from pathlib import Path
from mathutils import Vector, Matrix
p=Path(__file__).resolve().parent;q=p.parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
def mat(n,rgb,rough=.74,folder=None,stem=None):
 m=bpy.data.materials.new(n);m.diffuse_color=(*rgb,1);m.use_nodes=True;t=m.node_tree;b=t.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=rough
 if folder:
  for ch,key in [('albedo','Base Color'),('normal_gl','Normal'),('roughness','Roughness'),('metalness','Metallic')]:
   f=('unmarked_painted_albedo.png' if stem=='worn_painted' and ch=='albedo' else stem+'_'+ch+'.png');src=q/folder/f
   if stem=='asphalt02_rail_calibrated' and ch!='metalness':
    f={'albedo':'asphalt02_calibrated_albedo.png','normal_gl':'asphalt02_raw_normal_gl.png','roughness':'asphalt02_raw_roughness.png'}[ch];src=q/folder/f
    assert hashlib.sha256(src.read_bytes()).hexdigest()==ASPHALT_PINS[f]
   if ch=='metalness' and not src.exists():continue
   shutil.copy2(src,p/f);im=bpy.data.images.load(str(p/f));im.colorspace_settings.name='sRGB' if ch=='albedo' else 'Non-Color';n1=t.nodes.new('ShaderNodeTexImage');n1.image=im
   if key=='Normal':no=t.nodes.new('ShaderNodeNormalMap');no.inputs['Strength'].default_value=.50;t.links.new(n1.outputs[0],no.inputs['Color']);t.links.new(no.outputs[0],b.inputs[key])
   else:t.links.new(n1.outputs[0],b.inputs[key])
 return m
C=mat('Cement stained poured panels',(.21,.25,.2),.82,'mat_mossy_concrete_wall','mossy_concrete')
M=mat('Weathered folded steel',(.18,.14,.1),.67,'mat_corroded_steel_plate','corroded_steel_plate')
P=mat('Service wing neutral composite',(.26,.29,.25),.82,'mat_futuristic_composite_wall_panels','futuristic_composite')
I=mat('Blackened angle iron',(.063,.072,.064));G=mat('Dusty dark window glass',(.042,.062,.058),.36);F=mat('Old padded upholstery',(.115,.132,.092));V=mat('Rooted dull foliage',(.078,.11,.04));L=mat('Pale lamp lens',(.8,.68,.42));W=mat('Localized wet concrete',(.073,.087,.078),.25);b=L.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(1,.89,.60,1);b.inputs['Emission Strength'].default_value=1.35
R=mat('Neutral cast ribbed cement',(.31,.32,.28),.8,'mat_ribbed_precast_cement_cladding','ribbed_precast')
T=mat('Water-stained plaster infill',(.30,.29,.25),.78,'mat_water_stained_plaster','water_stained_plaster')
ASPHALT_PINS={'asphalt02_calibrated_albedo.png': '9c8fe4b643f81dbbda8fb584a9eb8c76ce721dd812b0cfb1beb588b5fdd78b1a', 'asphalt02_raw_normal_gl.png': 'f96c0a1664e556d233b3f76e8f70ab08af5b1c342786efb99b72b8854563440e', 'asphalt02_raw_roughness.png': '778fc203e68ddeee5fd42214f199a3d43498f46cda75a60dc9286074d81c9fff'}
A=mat('Photo-based fissured asphalt',(.09,.10,.09),.55,'bld_rail_siding/candidate_dead_rail_canyon_r2_final_corrected/release','asphalt02_rail_calibrated')
Pool=mat('Shallow standing runoff',(.023,.032,.030),.14)
A.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.25
Pool.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.36
Leaf2=mat('Weathered dark olive leaves',(.045,.073,.031),.88)
Paint=mat('Battered industrial painted panel',(.14,.22,.20),.8,'mat_painted_metal_panel_worn','worn_painted')
Tile=mat('Broken terrazzo retail floor',(.21,.21,.17),.8,'mat_broken_terrazzo_floor','broken_terrazzo_floor')
repeat={C.name:3.,M.name:2.,P.name:2.4,R.name:2.,T.name:2.,A.name:3.,Paint.name:1.,Tile.name:2.}
role='shell';groups={'shell':[],'interior':[],'stage':[]};H=3.60;doors=[];lights=[];stairs=[];slots=[];donor_instances=[]
def box(n,l,d,m,rad=.012):
 a,b,c=(v*.5 for v in d)
 vv=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
 ff=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(vv,[],ff);mesh.update()
 o=bpy.data.objects.new(n,mesh);s.collection.objects.link(o);o.location=l;mesh.materials.append(m)
 u=mesh.uv_layers.new(name='MetricUV')
 for f in mesh.polygons:
  a,b=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(f.normal[j]))]
  for k in f.loop_indices:
   x=mesh.vertices[mesh.loops[k].vertex_index].co;u.data[k].uv=((x[a]+l[a])/repeat.get(m.name,2.6),(x[b]+l[b])/repeat.get(m.name,2.6))
 if rad>=.02 and min(d)>.25:
  md=o.modifiers.new('Local tactile rolled edge','BEVEL');md.width=rad;md.segments=1
 groups[role].append(o);return o

def bar(n,a,b,w,m):
 A,B=Vector(a),Vector(b);o=box(n,(A+B)/2,(w,w,(B-A).length),m,.003);o.rotation_euler=(B-A).to_track_quat('Z','Y').to_euler()
def slab(n,x0,x1,y0,y1,z,m=C):
 box(n,((x0+x1)/2,(y0+y1)/2,z-.12),(x1-x0,y1-y0,.24),m)
def lamp(n,x,y,z,aim):
 box('Lantern_'+n+'_Cage',(x,y,z),(.47,.21,.112),M)
 box('Lantern_'+n+'_Lens',(x,y,z-.072),(.34,.15,.029),L,.004)
 for i in [-.12,0,.12]:box('Lantern_'+n+'_Wire',(x+i,y,z-.092),(.016,.165,.019),I,.003)
 lights.append({'name':'Lantern_'+n+'_Lens','position_m':[x,y,z-.072],'aim_m':aim,'palette':'pale yellow'})

def puddle(cx,cy,rx,ry,seed):
 rr=random.Random(seed);vs=[(cx,cy,-.017)]
 for j in range(22):
  a=j*math.tau/22;k=rr.uniform(.66,1.16)
  vs.append((cx+rx*math.cos(a)*k,cy+ry*math.sin(a)*k,-.017))
 me=bpy.data.meshes.new('Irregular shallow puddle');me.from_pydata(vs,[],[(0,1+j,1+(j+1)%22) for j in range(22)]);me.update()
 o=bpy.data.objects.new('Localized low runoff puddle',me);s.collection.objects.link(o);me.materials.append(Pool);groups[role].append(o)
 u=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  for k in f.loop_indices:
   v=me.vertices[me.loops[k].vertex_index].co;u.data[k].uv=(v.x/3,v.y/3)

def cable(n,a,b,sag,w,m=I):
 av,bv=Vector(a),Vector(b);points=[av.lerp(bv,j/24)-Vector((0,0,sag*4*(j/24)*(1-j/24))) for j in range(25)]
 side=Vector((0,1,0));vs=[];fs=[]
 for j,pt in enumerate(points):
  tangent=(points[min(24,j+1)]-points[max(0,j-1)]).normalized();s0=tangent.cross(side).normalized();s1=tangent.cross(s0).normalized()
  for i in range(6):vs.append(tuple(pt+w*(math.cos(i*math.tau/6)*s0+math.sin(i*math.tau/6)*s1)))
 for j in range(24):
  for i in range(6):fs.append((j*6+i,j*6+(i+1)%6,(j+1)*6+(i+1)%6,(j+1)*6+i))
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(m);groups[role].append(o)
 uv=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  for k in f.loop_indices:
   ii=me.loops[k].vertex_index;uv.data[k].uv=(ii//6/24,ii%6/6)

def tank(n,x,y,z,r,h):
 N=32;vs=[];fs=[]
 for level in [0,1]:
  for j in range(N):a=j*math.tau/N;vs.append((x+r*math.cos(a),y+r*math.sin(a),z+h*level))
 vs.append((x,y,z));vs.append((x,y,z+h))
 for j in range(N):
  jj=(j+1)%N;fs.extend([(j,jj,jj+N,j+N),(2*N,jj,j),(2*N+1,j+N,jj+N)])
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(M);groups[role].append(o)
 uv=me.uv_layers.new(name='MetricUV')
 for f in me.polygons:
  for k in f.loop_indices:
   v=me.vertices[me.loops[k].vertex_index].co
   uv.data[k].uv=((v.x-x)/(r*2)+.5,(v.y-y)/(r*2)+.5) if abs(f.normal.z)>.8 else (math.atan2(v.y-y,v.x-x)/math.tau+.5,(v.z-z)/max(.1,h))

def donor(asset,xy,angle=0):
 root=q.parent/'interiors'/'raw'/asset
 gltf=next(root.glob('*.gltf'))
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(gltf))
 imported=[o for o in bpy.data.objects if o not in before and o.type=='MESH'];assert imported
 bpy.context.view_layer.update()
 world=[o.matrix_world@Vector(c) for o in imported for c in o.bound_box]
 mid=Vector(((min(v.x for v in world)+max(v.x for v in world))/2,(min(v.y for v in world)+max(v.y for v in world))/2,min(v.z for v in world)))
 dims=[max(v[i] for v in world)-min(v[i] for v in world) for i in range(3)]
 metadata=json.loads((root/'meta.json').read_text());assert metadata['license']=='CC0 1.0'
 target_dims=[v/1000 for v in metadata['dimensions_mm']]
 factor=max(target_dims)/max(dims)
 assert .0001<factor<1000,(asset,dims,target_dims,factor)
 print('RETAIL METRIC DONOR',asset,'before_m',dims,'CC0_meta_m',target_dims,'factor',factor)

 rot=Matrix.Rotation(angle,4,'Z')
 for part,o in enumerate(sorted(imported,key=lambda a:a.name)):
  mw=o.matrix_world.copy();o.parent=None;o.data=o.data.copy();o.data.transform(Matrix.Translation(Vector(xy)-rot@(mid*factor))@rot@Matrix.Scale(factor,4)@mw);o.matrix_world=Matrix.Identity(4);o.name='CC0_R'+str(len(donor_instances)).zfill(3)+'_'+str(part).zfill(2)+'_'+asset;groups[role].append(o)
  for m in o.data.materials:
   if m and m.use_nodes:
    for no in m.node_tree.nodes:
     if no.type=='TEX_IMAGE' and no.image and no.image.filepath:
      src=Path(bpy.path.abspath(no.image.filepath))
      if src.is_file():
       target=p/(src.name if src.name.startswith(asset+'_') else asset+'_'+src.name)
       if not target.exists():shutil.copy2(src,target)
       no.image.filepath=str(target)
 bpy.context.view_layer.update()
 placed=[o.matrix_world@Vector(c) for o in imported for c in o.bound_box]
 dd=[max(v[i] for v in placed)-min(v[i] for v in placed) for i in range(3)];bb=min(v.z for v in placed)
 assert abs(bb-xy[2])<.006,(asset,'ground',bb,xy[2])
 # Height is invariant under the intended yaw; metadata max length must be plausible after yaw.
 assert max(dd)<=max(target_dims)*1.23 and max(dd)>=max(target_dims)*.80,(asset,'placed bbox',dd,target_dims)
 print('METRIC PLACED',asset,dd,'ground',bb)
 donor_instances.append({'asset':asset,'role':role,'names':[o.name for o in imported],'origin_m':list(xy),'actual_bbox_m':dd,'meta_dimensions_m':target_dims,'metric_factor':factor,'actual_bottom_m':bb})

 return imported

# SILT EXCHANGE: 48 x 24 m allocated plot, 36 x 17.6 shell footprint, 3 occupied levels.
rng=random.Random(2);basement_roll=rng.random();assert basement_roll>.35
bays=[(-18,-9,-8.74,T),(-9,-1,-8.10,C),(-1,8,-8.58,R),(8,18,-7.94,Paint)]
# Urban shell: varied real shop setbacks, shared columns, not randomly missing floor panels.
def shutter(x0,x1,y,z,lo,hi,material=M):
 # Every slat sits inside side channels, frame lintel attached to actual wall.
 for i in range(max(1,int((hi-lo)/.125))):
  zz=z+lo+.060+i*.125
  box('Rolled folded shutter horizontal slat',((x0+x1)/2,y-.035,zz),(x1-x0-.14,.12,.105),material)
 for x in [x0+.05,x1-.05]:box('Shutter fixed steel track',(x,y,z+(lo+hi)/2),(.09,.18,hi-lo),I)
 box('Shutter motor drum casing',((x0+x1)/2,y-.12,z+hi+.11),(x1-x0,.28,.22),M)
def glyph(n,x,y,z,wide,high,blade=False,scheme=0):
 # Separate weathered sign cabinets; varied angular invented glyphs independently drawn.
 if blade:
  box('Blade_'+n,(x,y,z),(.16,wide,high),Paint,.022)
  for h in [-high*.34,high*.34]:bar('Blade bracket grounded wall tie',(x,y,z+h),(x,y+.75,z+h),.074,M)
  for side in [-1,1]:
   for j in range(3):
    yy=y+(j-1)*wide*.26;zz=z+(.16 if (j+scheme)%2 else -.18)*high
    for a,b in [((yy-wide*.075,zz-high*.15),(yy+wide*.05,zz+high*.18)),((yy-wide*.03,zz+high*.05),(yy+wide*.07,zz+high*.05)),((yy+wide*.045,zz+high*.05),(yy+wide*.02,zz-high*.13))]:
     bar('Hand painted nonlexical glyph stroke',(x+side*.085,a[0],a[1]),(x+side*.085,b[0],b[1]),.022,T)
 else:
  box('Sign_'+n,(x,y,z),(wide,.17,high),M,.027)
  for dx in [-wide*.42,wide*.42]:bar('Board sign canopy bracket',(x+dx,y,z-.18),(x+dx,y+.6,z-.18),.06,I)
  for j in range(5):
   xx=x+(j-2)*wide*.16;zz=z
   rr=random.Random(scheme*13+j)
   shape=[(-.045,-.29),(.027,.22),(.078,-.08),(-.035,.03)]
   for i in range(2+(j+scheme)%2):
    a,b=shape[i],shape[i+1]
    bar('Faded invented sign stroke',(xx+a[0]*wide,y-.09,zz+a[1]*high),(xx+b[0]*wide,y-.09,zz+b[1]*high),.022,T)
def aircon(x,y,z):
 box('Salvaged box AC case',(x,y,z),(.79,.43,.54),Paint,.028)
 for jj in range(6):box('Recessed AC grille',(x,y-.24,z-.18+jj*.071),(.61,.058,.035),I)
 for xx in [x-.27,x+.27]:bar('AC grounded knee frame',(xx,y+.20,z-.35),(xx,y-.22,z-.25),.047,M)
def awning(x0,x1,y,z,material):
 center=(x0+x1)/2
 # Metal cover tilted about X for runoff; its supports are bolted back into facade.
 ob=box('Cantilevered shop sheet canopy',(center,y-.62,z),(x1-x0,1.4,.14),material,.0);ob.rotation_euler.x=.13
 for x in [x0+.16,x1-.13]:
  bar('Sharp awning support bracket',(x,y+.05,z-.65),(x,y-1.18,z-.02),.072,M)
 for i in range(8):
  x=x0+(x1-x0)*i/7;bar('Awning pressed stiffener',(x,y+.03,z+.08),(x,y-1.19,z-.09),.034,material)
role='shell'
for k in range(3):
 role='shell'
 z=k*H;left=-18 if k<2 else -11;right=18;fy=-8.74 if k==0 else (-8.40 if k==1 else -7.20)
 # Mass breaks across frontage, top third level set back from two-storey podium.
 if k==0:
  for bi,(a,c,y,m) in enumerate(bays):
   x=(a+c)/2;w=c-a
   for xx in [a+.27,c-.27]:box('Deep grounded shop jamb',(xx,y+.17,z+H/2),(.54,1.05,H),m)
   box('Concrete storefront lintel',(x,y,z+3.22),(w-.52,.64,.76),m)
   # Two trading entries open and clear, third fully dead shutter, fourth stair portal.
   if bi==2:shutter(a+.55,c-.55,y,z,0.05,2.75,Paint)
   else:
    opening=[-13.4,-5.2,None,13.3][bi];ow=2.7 if bi<2 else 2.8
    for xa,xb in [(a+.56,opening-ow/2),(opening+ow/2,c-.56)]:
     if xb-xa<.15:continue
     if bi==1:shutter(xa,xb,y,z,.07,2.75,M)
     else:
      box('Patched display plinth',((xa+xb)/2,y+.08,.41),(xb-xa,.53,.82),m)
      box('Dusty recessed display glazing',((xa+xb)/2,y+.19,1.72),(xb-xa,.08,1.8),G)
      for i in range(3):box('Glazing supported mullion',(xa+(xb-xa)*(i+.5)/3,y+.06,1.72),(.062,.15,1.8),M)
    box('Retracted security shutter coil',(opening,y-.18,2.65),(ow,.28,.27),M)
    doors.append({'name':'Street retail portal','center_m':[opening,y,z],'clear_m':[ow,2.515]})
   # Near-threshold graphic names and awning lip physically in facade geometry.
   awning(a+.72,c-.72,y-.07,3.08,M if bi%2 else Paint)
   glyph('ShopLedger_'+str(bi),x,y-.38,3.25,min(3.58,w*.57),.55,False,bi)
   if bi in [0,1,3]:glyph('MarketBlade_'+str(bi),c-.84,y-.74,4.73,1.10,1.63,True,bi+3)
   # Irregular retrofit bays, structurally supported panel repairs and exposed shutter cassette.
   for jj in range(3):
    xx=a+.91+jj*.19
    box('Bolted narrow ribbed shop-jamb patch',(xx,y-.46,1.41),(.14,.12,2.58),Paint)
    for zz in [.38,1.33,2.53]:box('Visible shop repair fastener',(xx,y-.535,zz),(.056,.038,.051),M)
   if bi==2:
    for xx in [a+.85,x,c-.87]:box('Closed shop anti-impact post',(xx,y-.66,.46),(.10,.15,.92),M)
    box('Heavy salvage storefront lower rub rail',(x,y-.71,.27),(w-.85,.13,.11),M)
   else:
    box('Offset canopy edge fascia rail',(x,y-1.13,2.96),(w-.95,.12,.29),Paint)
    for jj in range(4):box('Deep canopy patch joint bracket',(a+.85+jj*(w-1.7)/3,y-1.20,2.96),(.13,.11,.28),M)
   # Foreground curb clutter is on plot supported by actual main plinth.
   for xx in [a+.66,c-.66]:box('Shopfront impact guard base',(xx,y-.55,.18),(.36,.33,.36),M)
 else:
  xx=[-18,-9,-1,8,18] if k==1 else [-11,-4,3.5,10.2,18]
  for bi,(a,c) in enumerate(zip(xx,xx[1:])):
   m=[R,T,C,Paint][bi];y=fy+([-.18,.33,0,.22][bi])
   for x in [a+.22,c-.22]:box('Upper staggered concrete load pier',(x,y+(.14 if k<2 else -.24),z+H/2),(.44,.89,H),m)
   w=c-a;x=(a+c)/2
   box('Deep upper lintel',(x,y,z+3.00),(w-.44,.49,1.20),P)
   box('Upper facade sill',(x,y,z+.55),(w-.44,.49,1.10),m)
   if (bi+k)%3==1:
    shutter(a+.55,c-.55,y,z,1.12,2.33,M)
   else:
    for j in range(3):
     cx=a+.52+(j+.5)*(w-1.04)/3
     box('Recessed dust glass',(cx,y+.16,z+1.75),((w-1.04)/3-.10,.08,1.31),G)
     for dx in [-.38,.38]:box('Window casement bar',(cx+dx*(w-1.04)/3,y+.04,z+1.75),(.057,.13,1.48),M)
    if (bi+k)%2==0:
     # deterministic partial shutter plate rather than identical intact glass.
     shutter(a+.52,a+w*.45,y-.16,z,1.12,2.34,Paint)
   if bi in [0,2,3]:
    x0,x1=a+.53,c-.64;dp=1.05+.15*((bi+k)%3)
    box('Offset service balcony supported slab',((x0+x1)/2,y-dp/2,z+.11),(x1-x0,dp,.22),R)
    for wx in [x0+.38,x1-.36]:bar('Service balcony knee brace',(wx,y+.12,z-.62),(wx,y-dp+.11,z+.1),.10,M)
    for j in range(13):
     xx=x0+(x1-x0)*j/12;bar('Exterior balcony vertical rail',(xx,y-dp+.04,z+.22),(xx,y-dp+.04,z+1.12),.034,I)
    bar('Balcony top rail',(x0,y-dp+.04,z+1.12),(x1,y-dp+.04,z+1.12),.054,M)
    aircon(x1-.56,y-.38,z+1.55)
 # Rear elevation apertures; side walls use vertical relief and true grounded support.
 for j in range(6):
  xx=left+(right-left)*(j+.5)/6;w=(right-left)/6
  box('Rear cast pier',(xx-w*.45,8.52,z+H/2),(.42,.52,H),R)
  box('Rear lower sill',(xx,8.52,z+.56),(w-.4,.45,1.12),T)
  box('Rear upper lintel',(xx,8.52,z+2.97),(w-.4,.41,1.26),P)
  box('Inset rear narrow glazing',(xx,8.49,z+1.74),(w-.45,.081,1.26),G)
  for j2 in [-.22,.22]:box('Rear service casement',(xx+w*j2,8.7,z+1.74),(.071,.14,1.38),M)
 # Every rear module seam receives a grounded precast pier; close actual slit gaps.
 for j in range(7):
  xx=left+(right-left)*j/6
  box('Continuous rear blocked seam pier',(xx,8.52,z+H/2),(.48,.51,H),C if j%2 else T)
 for side,x in [(-1,left),(1,right)]:
  for j in range(4):
   ya=fy+1.0+j*(8.52-fy-1)/4;yb=fy+1.0+(j+1)*(8.52-fy-1)/4;ym=(ya+yb)/2
   box('Side solid low concrete bearing wall',(x,ym,z+.55),(.44,yb-ya,1.1),C)
   box('Side deep header',(x,ym,z+2.96),(.50,yb-ya,1.28),P)
   box('Side dark ventilation window',(x-side*.064,ym,z+1.76),(.12,yb-ya-.28,1.35),G)
   for j2 in [-.38,-.12,.12,.38]:box('Side bolted vertical louvers',(x+side*.15,ym+j2*(yb-ya),z+1.76),(.18,.08,1.44),M)
  box('Corner side-to-front solid closure',(x,fy+.43,z+H/2),(.52,1.08,H),R)
 # actual occupied slabs, split around switchback aperture; no hand-hidden floor.
 role='interior'
 if k==0:
  slab('Ground bearing retail slab',left+.20,right-.20,-8.74,8.39,z,Tile)
  # Actual left-shop threshold continuation; supports beyond door plane, no review terrain dependency.
  slab('Grounded retail entrance threshold apron',-14.84,-11.96,-9.30,-8.58,z,R)
 else:
  y0=-8.4 if k==1 else -7.2
  slab('Occupied floor west of stair aperture',left+.20,12.4,y0,8.39,z,Tile)
  slab('Occupied floor east of stair aperture',16.15,right-.20,y0,8.39,z,Tile)
  slab('Occupied south core landing',12.4,16.15,y0,-5.9,z,Tile)
  slab('Occupied rear core floor',12.4,16.15,-1.23,8.39,z,Tile)
 # interiors' full central cross-hall is y=-6.35, shops beyond via open entry.
 boundaries=[-9,-1,8] if k<2 else [-4,3.5,10.2]
 for x in boundaries:
  box('Tenant demising wall set back from cross-aisle',(x,-.93,z+1.62),(.17,7.35,3.24),T)
  box('Tenant separate rear stock division',(x,6.13,z+1.62),(.17,3.83,3.24),C)
 centers=[-13.4,-5.2,3.5,10.15] if k<2 else [-7.6,-.2,6.8,11.5]
 for bi,c in enumerate(centers):
  if bi==3: # east bay stock behind core, keep y<0 core clear
   rr=[(8.0,10.6),(11.95,12.35)]
  else:
   a=([left,-9,-1,8] if k<2 else [left,-4,3.5,10.2])[bi];d=([-9,-1,8,right] if k<2 else [-4,3.5,10.2,right])[bi]
   rr=[(a+.23,c-.75),(c+.75,d-.20)]
  for a,d in rr:
   if d-a>.12:box('Back-of-shop physical room division',((a+d)/2,4.25,z+1.62),(d-a,.18,3.24),T)
  if bi!=3:
   box('Stock room door header',(c,4.25,z+2.91),(1.5,.20,.52),C)
   doors.append({'name':'Stock room portal','center_m':[c,4.25,z],'clear_m':[1.5,2.65]})
   slots.append({'position_m':[c+.64,6.4,z],'floor':k})
  # off-axis counter, route along centerline clear.
  for j in [0,1]:
   x=c-2.0 if j==0 else c+2.05
   if bi==3:continue
   box('Scavenged counter bearing carcass',(x,-.4,z+.46),(.87,2.15,.92),Paint,.018)
   box('Counter rusted top skin',(x,-.4,z+.95),(1.03,2.24,.09),M)
   box('Cabinet toe plate',(x,-.4,z+.075),(.76,2.00,.15),I)
  if bi in [0,2] and k in [0,1]:
   lamp('Sales_'+str(k)+'_'+str(bi),c-1.22,-1.2,z+3.23,(c-1.8,-.25,z+.75))
 # core wall closer to x=12.25 and actual aperture south open on all floors.
 box('Stair core west fire partition',(12.22,-3.48,z+1.62),(.18,4.83,3.24),T)
 box('Stair core east protected wall',(16.32,-3.48,z+1.62),(.18,4.83,3.24),C)
 if k in [0,1]:
  d=H/20
  for j in range(10):
   ya=-5.54+j*.34;yb=-2.62-j*.34;za=z+(j+1)*d;zb=z+H*.5+(j+1)*d
   for x,y,h,label in [(13.39,ya,za,'outward'),(15.16,yb,zb,'return')]:
    box('Real '+label+' stair tread',(x,y,h-.065),(1.32,.365,.13),M)
    if j%3==0:
     for xpost in [x-.58,x+.58]:bar('Bolted guard upright',(xpost,y,h),(xpost,y,h+.90),.038,I)
  slab('Midflight switchback platform',12.4,16.15,-2.50,-1.23,z+H*.5,M)
  for x,ya,yb,za,zb in [(13.39,-5.54,-2.48,z+d,z+H*.5),(15.16,-2.62,-5.68,z+H*.5+d,z+H)]:
   for dx in [-.58,.58]:
    bar('Welded flight stringer',(x+dx,ya,za-.12),(x+dx,yb,zb-.12),.116,M)
    bar('Pale worn steel stair handrail',(x+dx,ya,za+.90),(x+dx,yb,zb+.90),.044,I)
  slab('Supported top stair landing joins corridor',12.4,16.15,-5.91,-5.65,z+H,M)
  stairs.append({'start_m':[13.39,-6.05,z],'turn_m':[14.275,-2.18,z+H*.5],'end_m':[15.16,-6.05,z+H],'width_m':1.32,'tread_m':.34,'rise_m':d})
  lamp('Stair_'+str(k),14.24,-5.15,z+3.20,(14,-4.2,z+.55))
# roof terraces physically supported by complete floor caps; top not designated playable.
role='shell'
slab('Two story low western terrace',-18,-11,-8.4,8.78,2*H,R)
slab('Two story front setback terrace',-11,18,-8.4,-7.2,2*H,R)
slab('Third story full roof',-11,18,-7.2,8.78,3*H,C)
for x0,x1,y,z,h in [(-18,-11,-8.4,2*H,.57),(-11,-2.5,-7.2,3*H,.58),(1,18,-7.2,3*H,.82)]:
 box('Broken-height rooftop retained edge',((x0+x1)/2,y,z+h/2),(x1-x0,.34,h),R)
for x,y,z,w,h in [(-14.3,4.9,2*H,3.8,1.85),(12.6,4.9,3*H,4.3,2.28),(-7.3,6.0,3*H,3.4,1.44)]:
 box('Roof improvised HVAC service shack',(x,y,z+h/2),(w,2.8,h),Paint)
 box('Heavy roof plant top canopy',(x,y,z+h+.075),(w+.24,3.04,.15),M)
 for j in range(7):box('Actual roof plant slat fin',(x,y-1.44,z+.3+j*.15),(w*.83,.07,.074),M)
for x,y,z,h in [(-15.3,-.2,2*H,1.7),(4.1,4.45,3*H,2.13)]:
 r=.68
 for dx in [-.44,.44]:
  for dy in [-.44,.44]:box('Tank pedestal bolted to roof',(x+dx,y+dy,z+.2),(.15,.15,.4),I)
 box('Tank cradle',(x,y,z+.44),(1.53,1.53,.14),M);tank('Round rusted market water reservoir',x,y,z+.50,r,h)
 bar('Roof tank service conduit',(x+r,y,z+.71),(x+r,y,z+.1),.11,M)
# Actual supported rooftop duct manifold / irregular service enclosure, scenic roof.
z=3*H
box('Asymmetric rooftop patch-service shelter',(-3.7,-2.70,z+.72),(3.1,2.7,1.44),Paint)
can=box('Rooftop shelter independent tilted canopy',(-3.7,-2.7,z+1.57),(3.34,2.95,.16),M);can.rotation_euler.x=.09
for x in [-4.8,-2.6]:bar('Roof shelter anchored wall brace',(x,-4.02,z+.16),(x,-4.60,z+1.43),.069,M)
for j in range(6):box('Shelter actual intake louvers',(-3.7,-4.09,z+.34+j*.15),(2.57,.072,.085),M)
for x in [-7.6,-4.9,-2.4,.2,2.8,5.5,8.0,10.6]:
 box('Roof manifold raised support pad',(x,3.85,z+.11),(.61,.56,.22),R)
 for dy in [-.20,.20]:box('Duct anchored bearing frame',(x,3.85+dy,z+.37),(.13,.14,.30),M)
box('Long linked rectangular roof HVAC trunk',(1.48,3.85,z+.69),(18.8,.66,.49),Paint)
for x in [-7.5,-4.9,-2.4,.2,2.8,5.5,8.,10.6]:box('HVAC mechanical raised flange',(x,3.85,z+.69),(.089,.74,.57),M)
for x in [-7.7,10.8]:
 box('Manifold ninety-degree plant return',(x,4.65,z+.69),(.66,1.75,.49),Paint)
 box('Duct plant shoulder collar',(x,5.5,z+.69),(.74,.10,.58),M)
for j in range(5):
 x=4.12+j*.80;y=-2.8+.15*math.sin(j);box('Stacked weathered maintenance roof sheet',(x,y,z+.095),(.70,.82,.19),M)
for j in range(4):
 x=-10.7+j*1.42;h=.43+.11*(j%3);box('Uneven west service parapet patch',(x,-7.19,z+h/2),(1.24,.30,h),C)
# Real triangular leaf clusters held by rooted stems, no floating scatter.
def leaf(n,a,b,wide,m):
 av,bv=Vector(a),Vector(b);mid=av.lerp(bv,.46);dir=(bv-av).normalized();side=dir.cross(Vector((0,1,.3))).normalized()*wide
 vs=[tuple(av),tuple(mid+side),tuple(bv),tuple(mid-side),tuple(mid+Vector((0,0,.025)))]
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);groups[role].append(o);me.materials.append(m)
 uv=me.uv_layers.new();uvs=[(0,.5),(.5,1),(1,.5),(.5,0),(.5,.5)]
 for poly in me.polygons:
  for l in poly.loop_indices:uv.data[l].uv=uvs[me.loops[l].vertex_index]
for ii,(x,y,zz) in enumerate([(-9.6,-7.05,z),(-8.75,-7.05,z),(-6.3,-7.05,z),(11.3,-7.05,z),(-16.9,-8.22,2*H)]):
 for j in range(4):
  xx=x+j*.14;start=(xx,y+.07,zz+.19);end=(xx+.11*math.sin(j),y-.20,zz-1.26-j*.21)
  cable('Roof rooted runoff vine',start,end,.034,.019,V)
  for i in range(5):
   aa=Vector(start).lerp(Vector(end),.15+i*.15);bb=aa+Vector(((-1)**i*.24,-.07,-.12))
   bar('Actual anchored leaf twig',aa,bb,.009,V);leaf('Fanned rooted leaf',bb,bb+Vector(((-1)**i*.17,-.035,-.12)),.072,V if i%2 else Leaf2)
for x,y,z in [(-16.6,6.9,2*H),(17.3,7.0,3*H)]:
 box('Roof aerial mount',(x,y,z+.09),(.42,.42,.18),M);bar('Antenna mast anchored',(x,y,z+.18),(x,y,z+3.0),.055,M)
 for j in range(3):bar('Radio aerial cross member',(x-.41,y,z+2.72+j*.11),(x+.41,y,z+2.72+j*.11),.029,I)
# Utility conduit network on front, anchored to structural column strips; shell-only stage links separate.
for x,y in [(-17.42,-8.87),(-8.7,-8.39),(7.75,-8.55),(17.6,-8.13)]:
 bar('Externally exposed water downpipe',(x,y,.31),(x,y,7.1),.102,M)
 for z in [.6,2.8,4.3,6.3]:box('Pipe wall saddle',(x,y+.11,z),(.25,.22,.17),I)
for x,y,h in [(-16.5,-8.95,6.95),(-8.72,-8.40,6.95),(5.86,-7.73,10.72)]:
 for j in range(4):
  cable('Rooted hanging vine stem',(x+j*.09,y+.13,h),(x-.25+j*.17,y-.17,h-1.8-j*.27),.08,.022,V)
  for i in range(5):
   z=h-.31-i*.27;bar('Short anchored vine branch',(x+j*.09,y-.03,z),(x+j*.09+(-1)**i*.22,y-.11,z-.18),.015,V)
# LICENSED CLOSE GEOMETRY — actual imported store rack, display shelving, crates and trash.
role='interior'
for k in range(3):
 z=k*H
 for bi,c in enumerate(([-13.4,-5.2,3.5] if k<2 else [-7.6,-.2,6.8])):
  # On sides of accessible bay; leave straight aisle center c,z.
  if k==0 or bi==0:
   donor('steel_frame_shelves_01',(c-2.86,1.75,z),math.pi/2)
   donor('wooden_display_shelves_01',(c+2.81,1.22,z),-math.pi/2)
   donor('wooden_crate_01',(c-1.75,7.2,z),0.16)
   donor('trashbag',(c+2.35,5.7,z),-.4)
 # close grounded packaging on physically designed counter surfaces takes small generic cartons.
# Authentic stocked floor rows in the two visible ground store rooms. Each donor is normalized
# from actual original CC0 dimension metadata; known central walk path x=c remains free.
for c in [-13.4,-5.2,3.5]:
 donor('steel_frame_shelves_01',(c-2.65,6.31,0),math.pi/2)
 donor('wooden_display_shelves_01',(c+2.62,7.28,0),math.pi/2)
 donor('wooden_crate_01',(c+1.75,6.72,0),-.12)
 donor('wooden_crate_01',(c-2.05,5.52,0),.17)
 # Physical cabinet shelf bank with true floor supports and stock seated on explicit shelf boards.
 for dx in [-.56,.56]:
  for yy in [7.77,8.14]:box('Grounded shelf post',(c+dx+2.05,yy,.88),(.065,.065,1.76),I)
 for j,z in enumerate([.18,.73,1.25]):
  box('Bolted rear stock shelf deck',(c+2.05,7.955,z),(1.22,.43,.075),M)
  for i in range(3):
   x=c+1.68+i*.36;h=.21+.04*((i+j)%2)
   box('Scavenged sealed stock carton',(x,7.95,z+.0375+h/2),(.26,.31,h),T if i%2 else Paint)
 lamp('StockRoom_'+str(c),c+.1,6.54,3.17,(c+1.75,7.22,.65))
 # Explicit shelf stocked near entrance; leave the central approach x=c unobstructed.
 donor('wooden_crate_01',(c-2.62,-3.06,0),.10)
 donor('wooden_display_shelves_01',(c+2.62,-3.25,0),math.pi/2)
 for dx in [-.46,.46]:
  for y in [-2.72,-1.99]:box('Retail freestanding steel display leg',(c-2.19+dx,y,.40),(.065,.065,.8),I)
 box('Open display metal shelf skin',(c-2.19,-2.35,.84),(1.04,.86,.08),M)
 for j in range(4):
  xx=c-2.50+j*.215
  box('Offloaded paper product stack',(xx,-2.36,.98),(.16,.38,.20),T if j%2 else Paint)
 # Unpowered register mounted on the first existing solid counter top z=.995.
 box('Dead register pedestal',(c-2.0,.22,1.12),(.25,.25,.25),M)
 box('Dead register keyboard',(c-2.0,.02,1.27),(.52,.40,.08),I)
 box('Raised unpowered cashier screen',(c-2.0,.20,1.51),(.54,.089,.40),Paint)
 box('Recessed dark dead screen panel',(c-2.0,.146,1.51),(.43,.022,.29),G)
 for jj in range(5):
  box('Tiny unlit register tactile key',(c-2.18+jj*.085,-.06,1.327),(.047,.052,.024),T)
 # Existing countertop edge trim and drawer seams give checkout actual functional visual identity.
 for side in [-1,1]:
  x=c+side*2.0;box('Counter front metal fascia seam',(x,-1.50,.67),(.77,.059,.49),Paint)
  box('Counter elongated drawer pull',(x,-1.54,.78),(.32,.054,.035),M)

 for j in range(5):
  xx=c-2.0+(.17 if j%2 else -.17);yy=-1.16+j*.37
  box('Discarded discolored stock carton',(xx,yy,1.14),(.24,.27,.29),T if j%2 else Paint,.005)
 for j in range(3):box('Stock tied shelf return tray',(c+2.05,-.98+j*.51,1.08),(.34,.32,.17),M)
lamp('StreetThreshold',-13.4,-8.04,2.80,(-13.4,-8.35,.45))
lamp('StreetThreshold2',-5.2,-7.48,2.80,(-5.2,-7.85,.45))
# Review-only side lane. Dense mixed-height opposing row, cross-street termination, three depth strata.
role='stage'
box('Canyon road photo asphalt datum',(1,-14.25,-.17),(55,11.3,.30),A)
for i in range(15):
 x=-24+i*3.5
 box('Chipped connected curb stepping',(x,-10.70,.035),(3.44,.42,.15),R)
 box('Off-round broken sidewalk paving',(x,-10.17,.029),(3.41,.58,.13),T if i%2 else R)
for i,(x,cy,rx,ry) in enumerate([(-17,-14.55,2.2,1.02),(-8.5,-15.7,1.57,.63),(-2.5,-12.3,1.02,.8),(10,-15.1,2.1,.65),(17,-13.2,.98,.5)]):puddle(x,cy,rx,ry,31+i)
for j in range(7):
 x=-22+j*7.2;w=6.88;y=-19.8+(j%3)*.27;h=[14.6,20.2,17.8,26.1,22.5,18.6,23.3][j]
 box('Opposing shop row massive reinforced body',(x,y-1.2,h/2),(w,2.5,h),R if j%2 else T)
 # near opposing shop front shutter, actual layered facade fittings.
 shutter(x-w*.46,x+w*.46,y+.12,0,.06,2.67,M if j%2 else Paint)
 awning(x-w*.44,x+w*.44,y+.15,3.12,Paint)
 for k in range(1,int(h/3.6)):
  z=k*3.6
  box('Opposing old bearing lintel',(x,y+.12,z+.18),(w,.36,.35),R)
  for a in [-.30,0,.30]:
   box('Opposing setback gloomy window',(x+w*a,y+.16,z+1.81),(w*.24,.08,1.38),G)
   for dx in [-.09,.09]:box('Opposing recess casement',(x+w*(a+dx),y+.24,z+1.81),(.078,.15,1.44),M)
  if (j+k)%3!=0:
   box('Opposing staggered stacked balcony',(x,y+.63,z+.12),(w*.66,1.03,.24),R)
   for xx in [x-w*.28,x+w*.28]:bar('Opposite physical balcony knee',(xx,y+.13,z-.56),(xx,y+1.09,z+.11),.08,M)
   for i in range(11):
    xx=x-w*.30+i*w*.06;bar('Opposite facade guard post',(xx,y+1.12,z+.23),(xx,y+1.12,z+1.12),.035,I)
   bar('Opposite rail cross member',(x-w*.30,y+1.12,z+1.12),(x+w*.30,y+1.12,z+1.12),.045,I)
  if (j+k)%4==2:aircon(x+w*.31,y+.43,z+1.2)
 # utility cables fixed to wall conduit saddles.
 bar('Opposing attached water conduit',(x+w*.44,y+.37,.3),(x+w*.44,y+.37,h-.5),.10,M)
for j,(x,y,h,w) in enumerate([(25,-12.8,17.3,6.5),(30,-13.9,27.4,5.1),(34,-12.3,34.1,7.2)]):
 box('Layered lane termination concrete mass',(x,y,h/2),(w,8.2,h),R)
 for k in range(1,int(h/3.6)):
  for c in [-1,0,1]:box('Terminating structure inset dark bay',(x-w/2-.055,y+c*2.4,k*3.6+1.4),(.12,1.72,1.45),G)
for group,x,h in [(0,-15.1,4.8),(1,-6.0,6.20),(2,5.0,7.3)]:
 for j in range(5):
  cable('Asymmetrical alley catenary loom',(x+j*.36,-8.45,h+j*.06),(x-.75+j*.14,-18.6,h+.35+j*.065),.6+j*.18+group*.12,.012+(j%3)*.004)
 for y in [-8.55,-18.72]:box('Grouped cable anchor wall plate',(x+.5,y,h+.12),(1.75,.18,.43),M)
# Grounding and clutter clustered along curb, not obstructing playable exported routes.
for x,y in [(-16.8,-10.01),(-14.1,-10.12),(-6.8,-10.14),(2.5,-10.12)]:
 donor('wooden_crate_01',(x,y,.096),.14)
 donor('trashbag',(x+.57,y-.26,-.02),-.2)
 for j in range(4):
  o=box('Curb scattered folded paper and plate',(x+.15*j,y-.65+j*.05,-.005),(.25,.16,.026),T if j%2 else M,.0);o.rotation_euler.z=j*.5
# Additional irregular contextual curb grit/flat refuse in tight clusters, not random road center.
for ii,(cx,cy) in enumerate([(-20,-11.2),(-14.8,-10.98),(-7.7,-11.0),(2.7,-10.9),(12.6,-11.1)]):
 rr=random.Random(400+ii)
 for j in range(12):
  x=cx+rr.uniform(-.65,.65);y=cy+rr.uniform(-.25,.18);z=-.005
  ob=box('Clustered torn packaging and flattened scrap',(x,y,z),(.12+rr.random()*.31,.07+rr.random()*.20,.029),T if j%3 else M,.0);ob.rotation_euler.z=rr.uniform(-math.pi,math.pi)
 # Real crumpled profile linked to curb small support, low weed protrusions.
 for j in range(4):
  x=cx+.12*j;y=cy+.10
  bar('Rooted narrow curb sprig',(x,y,-.003),(x+.07*(-1)**j,y+.04,.20+j*.03),.013,V)
for xx in [-19,-7,5,15]:
 box('Curb drain housing',(xx,-10.92,.007),(.61,.33,.048),I)
 for i in range(6):box('Physical drain grate',(xx-.25+i*.093,-10.92,.037),(.034,.31,.038),M)

# Direct linear channel binding on local CC0 donor textures for FBX.
if os.getenv('FLOORFALL_EXPORT')=='1':
 import numpy as np
 packed={};processed=set()
 for o in groups['shell']+groups['interior']+groups['stage']:
  if not o.name.startswith('CC0_'):continue
  for m in o.data.materials:
   if not m or not m.use_nodes or m.name in processed:continue
   processed.add(m.name)
   nt=m.node_tree;bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
   if not bs:continue
   arm=next((n.image for n in nt.nodes if n.type=='TEX_IMAGE' and n.image and '_arm_' in Path(n.image.filepath).name.lower()),None)
   if arm is None:continue
   print('Direct source ARM',m.name,arm.filepath)
   key=Path(arm.filepath).stem
   if key not in packed:
    arm.colorspace_settings.name='Non-Color';ww,hh=arm.size
    a=np.empty(ww*hh*4,dtype=np.float32);arm.pixels.foreach_get(a);a=a.reshape((-1,4))
    pair=[]
    for chan,label in [(1,'roughness'),(2,'metalness')]:
     target=p/(key.replace('_arm_','_')+'_'+label+'.png')
     im=bpy.data.images.new(target.stem,ww,hh,alpha=False,float_buffer=False);im.colorspace_settings.name='Non-Color'
     rgba=np.empty((ww*hh,4),dtype=np.float32);rgba[:,:3]=a[:,chan,None];rgba[:,3]=1;im.pixels.foreach_set(rgba.ravel())
     im.filepath_raw=str(target);im.file_format='PNG';im.save();pair.append(im);print('Direct derived map',target)
    packed[key]=pair
   for im,socket in zip(packed[key],['Roughness','Metallic']):
    n=nt.nodes.new('ShaderNodeTexImage');n.image=im;nt.links.new(n.outputs['Color'],bs.inputs[socket])
for kind in groups:
 co=bpy.data.collections.new({'shell':'EXPORT_SHELL','interior':'EXPORT_INTERIOR','stage':'REVIEW_CONTEXT_NOT_EXPORTED'}[kind]);s.collection.children.link(co)
 for o in groups[kind]:
  for oldco in list(o.users_collection):oldco.objects.unlink(o)
  co.objects.link(o)
if os.getenv('FLOORFALL_EXPORT')=='1':
 dg=bpy.context.evaluated_depsgraph_get();tri={}
 for kind in ['shell','interior']:
  bpy.ops.object.select_all(action='DESELECT')
  for o in groups[kind]:
   e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();tri[o.name]=len(me.loop_triangles);e.to_mesh_clear();o.select_set(True)
  bpy.context.view_layer.objects.active=groups[kind][0]
  bpy.ops.export_scene.fbx(filepath=str(p/('retail_block_'+kind+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',apply_unit_scale=True)
 assert max(tri.values())<17000
 (p/'manifest.json').write_text(json.dumps({'status':'unverified candidate; actual stair headroom and roof connection not claimed','plot_m':[48,24],'units':'m','origin_m':[0,0,0],'floor_count':3,'roof':{'surface_z_m':10.8,'walkable_design':'unoccupied service roof, scenic only'},'basement':{'seed':2,'roll':basement_roll,'chance':.35,'built':False},'doors':doors,'stairs':stairs,'lights':lights,'chest_slots':slots,'donor_instances':[d for d in donor_instances if d['role']!='stage'],'triangles_by_object':tri},indent=2))
 for im in bpy.data.images:
  if im.filepath and (p/Path(im.filepath).name).is_file():im.filepath='//'+Path(im.filepath).name
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'retail_block_master.blend'))
 if os.getenv('FLOORFALL_RENDER')!='1':raise SystemExit(0)


s.world=bpy.data.worlds.new('Overcast alley air');s.world.use_nodes=True;bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.31,.38,.38,1);bg.inputs[1].default_value=.51
def light(n,l,t,e,w,c):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.size=w;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
light('Sky-directed exterior overcast daylight',(-5,-13,23),(0,-8,5),12800,9,(.83,.95,1))
for a in lights:
 x,y,z=a['position_m'];light(a['name'],(x,y,z-.09),a['aim_m'],260,.42,(1,.88,.60))
# Isolated complete wide only: review context not exported, shell+interior always visible.
box('REVIEW isolation ground datum',(0,0,-.32),(48,24,.15),C);pad=groups['stage'][-1]
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;s.render.engine='BLENDER_EEVEE';s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.view_settings.exposure=.06
views=[('street_eye',(-24,-15.65,1.68),(-2.9,-10.3,5.15),29,False),('wide_complete',(29,-38,17),(0,-.4,5.8),27,True),('shop_threshold',(-13.4,-11.3,1.67),(-13.82,-2.6,1.29),27,False),('sale_aisle',(-13.4,-4.95,1.65),(-15.47,-.25,1.1),26,False),('stock_room',(-5.2,5.03,1.66),(-6.98,7.18,1.06),25,False),('stairs',(13.15,-6.35,1.65),(14.47,-2.7,2.1),27,False),('roof',(19,-11,18),(0,2,8.5),28,True)]
for n,l,t,f,iso in views:
 for o in groups['stage']:o.hide_render=iso
 pad.hide_render=not iso
 cam.location=l;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=f;s.render.filepath=str(p/('preview_blockout_'+n+'.png'));bpy.ops.render.render(write_still=True)
