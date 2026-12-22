from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR9.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('box(geo,"Asphalt spine",37,-.66,91,31.2,1.05,668,C(61,62,56),M.Asphalt,true)','''box(geo,"Asphalt spine",37,-.66,91,31.2,1.05,668,C(61,62,56),M.Asphalt,true)
-- Beyond the cross street, a true grade crest softens the sky-floor cutoff rather than blacking the route with a card.
local function grade(n,x,w,z1,z2,y1,y2,color,material)
 local dy=y2-y1;local dz=z2-z1;local angle=math.atan2(dy,dz)
 local a=box(geo,n,x,(y1+y2)*.5-.45,(z1+z2)*.5,w,.9,math.sqrt(dy*dy+dz*dz),color,material,true)
 a.CFrame*=CFrame.Angles(-angle,0,0)
 return a
end
grade("Continuous distant grade crest asphalt",37,31.2,342,459,-.117,15.6,C(97,100,88),M.Asphalt)
grade("Left sidewalk rises with distant grade",17.75,7.5,342,459,.018,15.75,C(106,108,96),M.Concrete)
grade("Right sidewalk rises with distant grade",55.37,6.14,342,459,.018,15.75,C(106,108,96),M.Concrete)
box(geo,"Graded far block continuation",36,15.19,511,68,.81,104,C(98,101,93),M.Asphalt,true)''')
ch('25,.017,.20,C(127,125,105)','25,.018,.61,C(151,146,122)')
ch('rng:NextNumber(.36,.71),.016,1.35','rng:NextNumber(.56,.91),.016,1.62')
ch('local function sidelight(a,b,opaque)','local function sidelight(a,b,opaque)')
ch('vb("Recessed mullioned side screen",depth,dorY,mid,.15,4.38,span,opaque and C(65,62,51) or C(53,60,52),opaque and M.Wood or M.SmoothPlastic,true)','''if opaque then
  vb("Recessed blanked side screen",depth,dorY,mid,.15,4.38,span,C(65,62,51),M.Wood,true)
 else
  vb("Deep dark shutter behind the side glazing",depth+.025,dorY,mid,.105,4.38,span,C(43,46,35),M.Metal,true)
  for k=1,3 do
   local position=a+span*(k-.5)/3
   local pane=vb("Leaded physical old side glazing",depth+.123,dorY+.12,position,.033,3.86,span/3-.044,
       k==1 and C(75,82,68) or C(68,72,63),M.Glass)
   pane.Transparency=(k==3 and .32 or .21);pane.Reflectance=.10;pane.CastShadow=false
  end
  vb("Supported side glass bottom stop",depth+.130,H0+.53,mid,.10,.081,span,C(67,65,49),M.Metal)
 end''')
ch('vb("Deep split panel in service door",dX+.34,H0+2.92,nearDoor,.06,1.20,doorW-.47,C(48,55,47),M.SmoothPlastic)','''vb("Deep glazing pocket behind door transom",dX+.34,H0+2.92,nearDoor,.06,1.20,doorW-.47,C(43,49,40),M.SmoothPlastic)
for k=1,3 do
 local p=vb("Old service transom real glass",dX+.391,H0+2.92,nearDoor+(k-2)*.77,.032,1.12,.736,
     C(72+k*3,76+k*2,66),M.Glass)
 p.Transparency=k==1 and .37 or .21;p.Reflectance=.09;p.CastShadow=false
end''')
ch('V(15.03,1.02,z-.06)','V(15.49,.11,z-.17)')
ch('light.Color=C(249,226,164);light.Brightness=5.2;light.Range=12','light.Color=C(246,224,169);light.Brightness=5.8;light.Range=12')
ch('light.Angle=73;light.Shadows=true','light.Angle=79;light.Shadows=true')
ch('-- Sheltered first-floor walls collect organic growth','''-- Pooled surface films use broken footprints on original road height; not emitted local lights.
for i,t in ipairs({{21.93,-9.4,1.4},{22.72,-1.9,.91},{23.42,8.1,1.8},{23.07,12.5,1.23},{26.2,20,2.11},{50.17,29.8,1.4}}) do
 local xx,zz,span=table.unpack(t)
 for j=1,5 do
  local u=xx+(j-3)*.34+rng:NextNumber(-.2,.2)
  local v=zz+rng:NextNumber(-.78,.78)
  local b=box(detail,"Wet low-spot lobe above asphalt",u,-.115,v,.010,span*rng:NextNumber(.30,.75),span*rng:NextNumber(1.19,1.75),C(76,79,69),M.SmoothPlastic)
  b.Shape=Enum.PartType.Cylinder;b.CFrame*=CFrame.Angles(0,0,math.pi/2);b.Reflectance=.18;b.CastShadow=false
 end
end
-- Sheltered first-floor walls collect organic growth''')
ch('L.EnvironmentDiffuseScale=.56;L.EnvironmentSpecularScale=.30','L.EnvironmentDiffuseScale=.55;L.EnvironmentSpecularScale=.48;L.ShadowSoftness=.52')
ch('print(string.format("[PHOTO R9 ENGINE]','''local road=RaycastParams.new();road.FilterType=Enum.RaycastFilterType.Include;road.FilterDescendantsInstances={geo}
local support,clear=0,0
for _,x in ipairs({-38,-15,17.8,37,55,86,117}) do
 local sample=V(x,.32,142)
 if W:Raycast(sample,Vector3.new(0,-2,0),road) then support+=1 end
 if not W:Raycast(sample,Vector3.new(0,6,0),road) then clear+=1 end
end
print(string.format("[PHOTO R10 JUNCTION] crossStreetSupports=%d/7 crossStreetClear=%d/7 style=%s priority=%s",support,clear,L.LightingStyle.Name,tostring(L.PrioritizeLightingQuality)))
print(string.format("[PHOTO R10 ENGINE]''')
ch('[PHOTO R9 ENTRY]','[PHOTO R10 ENTRY]')
(p/'RouteR10.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r9.py').read_text(encoding='utf-8-sig').replace('R9','R10')
key="assert len([x for x in q.iter('Item') if x.get('class')=='MeshPart'])==14"
assert b.count(key)==1
b=b.replace(key,'''lighting=next(x for x in q.iter('Item') if x.get('class')=='Lighting')
tag(lighting,'LightingStyle').text='0'
tag(lighting,'Technology').text='4'
tag(lighting,'PrioritizeLightingQuality').text='true'
'''+key)
(p/'build_place_r10.py').write_text(b,encoding='utf-8')

