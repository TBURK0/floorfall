from pathlib import Path
p=Path(__file__).parent
old=(p/'RouteR5.server.luau').read_text(encoding='utf-8-sig')
assert old.count('-- One rare pale fixture:')==1
vest='''-- Replace the two identical gates by an unambiguous service threshold and a single original-size industrial gate.
-- Front datum and openings copied from the existing reference-derived A wall generator.
local frontWall=assert(hero:FindFirstChild("01 Old red pressed brick"))
local oldGates=assert(hero:FindFirstChild("10 Dull galvanized rolling gate"))
oldGates.Transparency=1;oldGates.CanCollide=false;oldGates.CanQuery=false
frontWall.CanCollide=false;frontWall.CanQuery=false
local venue=Instance.new("Folder",root);venue.Name="Registry storefront and correct front-wall colliders"
local A=-12.25;local B=-2.35;local D0=.10;local D1=12.40;local H0=.65;local H1=5.55
local function vb(n,x,y,z,sx,sy,sz,col,mat,solid)
 return box(venue,n,x,y,z,sx,sy,sz,col,mat,solid)
end
local function collider(n,z0,z1,y0,y1)
 local p=vb(n,13.62,(y0+y1)*.5,(z0+z1)*.5,.82,y1-y0,z1-z0,brickA,M.Brick,true)
 p.Transparency=1;p.CastShadow=false
end
local panels={{-14,A},{B,D0},{D1,14}}
for _,pair in ipairs(panels) do collider("Ground wall bearing collider",pair[1],pair[2],.2,H1) end
collider("Upper wall volume collider",-14,14,H1,32.49)
collider("Original low masonry threshold",-14,14,.2,H0)
-- Left: real return cheeks and dark depth, full arch and opening retained.
local nearDoor=-7.18
local floorH=.649
vb("Entry floor sill and weathered ramp lip",13.24,floorH-.054,(A+B)/2,2.32,.105,B-A-.18,stone,M.Limestone,true)
vb("Entry overhead brick soffit",13.03,H1-.09,(A+B)/2,2.07,.18,B-A,brickA,M.Brick)
for _,z in ipairs({A+.08,B-.08}) do
 vb("Mortared deep reveal cheek",13.0,(H0+H1)*.5,z,2.13,H1-H0,.19,brickB,M.Brick,true)
 vb("Flush steel corner angle",14.02,(H0+H1)*.5,z,.15,H1-H0,.174,iron,M.Metal)
end
-- Offset door versus door-and-glass bay. Its back is closed; this is a 2-stud vestibule, not an interior route.
local doorW=2.90;local dorY=H0+2.19;local dX=11.97
vb("Service door actual raised frame",dX+.09,dorY,nearDoor,.23,4.55,doorW+.28,C(65,63,50),M.Metal,true)
vb("Existing opaque divided hardwood service leaf",dX+.23,dorY,nearDoor,.19,4.30,doorW,C(70,70,56),M.WoodPlanks,true)
vb("Heavy brass footplate",dX+.351,H0+.41,nearDoor,.075,.53,doorW-.18,C(97,82,60),M.Metal)
vb("Deep split panel in service door",dX+.34,H0+2.92,nearDoor,.06,1.20,doorW-.47,C(48,55,47),M.SmoothPlastic)
for _,dz in ipairs({-.76,0,.76}) do vb("Subtle glazing bar",dX+.394,H0+2.92,nearDoor+dz,.072,1.24,.068,C(70,70,56),M.Metal) end
local pull=vb("Tall vertical worn access pull",dX+.43,H0+1.63,nearDoor-.98,.09,.491,.12,C(120,110,78),M.Metal)
for _,dy in ipairs({-.215,.215}) do vb("Pull standoff",dX+.39,H0+1.63+dy,nearDoor-.98,.155,.066,.12,C(120,110,78),M.Metal) end
local function sidelight(a,b,opaque)
 local mid=(a+b)*.5;local span=b-a;local depth=dX+(opaque and .09 or -.12)
 vb("Recessed mullioned side screen",depth,dorY,mid,.15,4.38,span,opaque and C(65,62,51) or C(53,60,52),opaque and M.WoodPlanks or M.SmoothPlastic,true)
 vb("Metal reinforced side screen bottom",depth+.12,H0+.48,mid,.12,.84,span-.1,C(68,64,48),M.Metal)
 vb("Sightline horizontal bronze rail",depth+.11,H0+2.58,mid,.095,.075,span-.06,C(73,69,52),M.Metal)
 for j=0,3 do
  local u=a+.12+(span-.24)*j/3
  vb("Recessed side screen jamb",depth+.115,dorY,u,.11,4.39,.075,C(60,61,48),M.Metal)
 end
end
sidelight(A+.12,nearDoor-doorW*.56,true)
sidelight(nearDoor+doorW*.56,B-.12,false)
local placard=vb("Registry location enamel placard",14.30,6.54,-7.2,.12,.58,2.84,C(61,62,50),M.Metal)
placard.CFrame=CFrame.lookAt(placard.Position,placard.Position+V(1,0,0))
placard.Size=Vector3.new(2.84,.58,.12)
local ui=Instance.new("SurfaceGui",placard);ui.Name="Non-emissive lettering";ui.Face=Enum.NormalId.Front
ui.LightInfluence=1;ui.AlwaysOnTop=false;ui.CanvasSize=Vector2.new(568,116)
local label=Instance.new("TextLabel",ui);label.Font=Enum.Font.GothamBold;label.Text="DISTRICT REGISTRY"
label.TextScaled=false;label.TextSize=43;label.Size=UDim2.fromScale(1,1);label.BackgroundTransparency=1;label.TextColor3=C(190,179,148)
-- Right: single closed industrial gate for contrast; doorway not visually advertised as accessible.
local gX=13.43;local gZ=(D0+D1)*.5
vb("Single intact steel delivery gate",gX,(H0+H1)*.5,gZ,.16,H1-H0,D1-D0,C(58,59,49),M.Metal,true)
for j=1,21 do
 vb("Rolled steel fitted corrugation",gX+.091,H0+.17+j*.211,gZ,.074,.056,D1-D0-.38,C(62+j%5,64+j%4,53+j%6),M.Metal)
end
for _,z in ipairs({D0+.12,D1-.12}) do
 vb("Recessed delivery track side",gX+.04,(H0+H1)*.5,z,.29,H1-H0,.21,iron,M.Metal)
end
vb("Oxidized gate kick / reinforces bottom",gX+.104,H0+.31,gZ,.088,.44,D1-D0-.34,C(74,70,49),M.CorrodedMetal)
-- Budgeted proof rays point through the vestibule mouth; no invisible shutter collision may block it.
local probe=RaycastParams.new();probe.FilterType=Enum.RaycastFilterType.Include;probe.FilterDescendantsInstances={venue}
local mouth=0;local deepest=math.huge
for _,dz in ipairs({-.87,0,.87}) do
 for _,hy in ipairs({1.0,2.4,4.1}) do
  local hit=W:Raycast(V(15,hy,nearDoor+dz),V(-7,0,0),probe)
  if hit and hit.Distance>2.2 and hit.Distance<3.5 then deepest=math.min(deepest,hit.Distance);mouth+=1 end
 end
end
print(string.format("[PHOTO R6 ENTRY] openingRays=%d/9 minDoorRecessFrom15=%.2f studs parts=%d closedInterior=true",mouth,deepest,#venue:GetChildren()))
'''
s=old.replace('-- One rare pale fixture:',vest+'\n-- One rare pale fixture:').replace('[PHOTO R5 ENGINE]','[PHOTO R6 ENGINE]')
assert s.count('local x,z,y=14.66,-2.44,6.10')==1
s=s.replace('local x,z,y=14.66,-2.44,6.10','local x,z,y=14.66,-7.18,6.15').replace('V(15.01,1.02,z-.21)','V(13.62,1.12,z-.06)')
s=s.replace('local zEnd=-3.47','local zEnd=-7.37')
(p/'RouteR6.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r5.py').read_text(encoding='utf-8-sig')
b=b.replace("Floorfall_Photo_Corner_R5.rbxlx","Floorfall_Photo_Corner_R6.rbxlx").replace("RouteR5.server.luau","RouteR6.server.luau").replace("[PHOTO R5 PERF]","[PHOTO R6 PERF]")
b=b.replace("V(18.35,4.85,-10.1),V(13.93,4.8,1.4),49","V(18.7,4.85,-12.9),V(12.01,3.2,-7.18),49")
(p/'build_place_r6.py').write_text(b,encoding='utf-8')

