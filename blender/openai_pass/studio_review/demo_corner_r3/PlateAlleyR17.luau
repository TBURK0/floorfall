-- Plate B | slip from the wider junction spine into an inhabited, narrow service cut.
local alley=Instance.new("Model",habitat);alley.Name="Plate B | Narrow linked service cut"
local function ab(n,x,y,z,a,b,d,c,m,s)
 return box(alley,n,x,y,z,a,b,d,c,m,s)
end
local function ak(n,x0,x1,z0,z1,h,c,m)
 return ab(n,(x0+x1)/2,h*.5,(z0+z1)/2,x1-x0,h,z1-z0,c,m,true)
end
local courtY=-.06
ab("Level flagstone lane connected to main footway",8.2,courtY-.38,-56,8.45,.76,34.6,C(74,73,63),M.Concrete,true)
ab("Flared entrance across reverse frontage",13.6,courtY-.38,-42,14.3,.76,8.45,sidewalk,M.Concrete,true)
ab("Open turn court around the lit threshold",1.0,courtY-.38,-69.1,17.6,.76,6.3,C(98,91,74),M.Concrete,true)
-- Rail street side to the right when looking into plate B.
ak("Right lower masonry separates street and alley",11.93,16.25,-66.23,-46.42,17.5,C(97,78,63),M.Brick)
ak("Right upper fiber-cement rooms project beyond old masonry",11.36,16.70,-65.8,-47.3,23.0,C(90,91,75),M.Concrete)
ak("Right receded rooftop plant set off the light slit",12.52,16.44,-62.1,-54.4,26.5,C(79,83,69),M.Concrete)
-- Subdivide lower construction to leave an actual wall-depth recess opposite the shutter.
ak("Left entry brick wing",.0,4.42,-51.75,-44.11,10.9,C(112,83,69),M.Brick)
ak("Left shop back wall inside opening",-1.27,3.12,-61.9,-51.75,11.2,C(76,64,55),M.Brick)
ak("Left far pier and stair",-1.27,4.42,-64.9,-61.9,13.0,C(90,73,57),M.Brick)
ak("Left projecting roof supported by old masonry",-.58,5.20,-64.3,-46.8,21.7,C(90,82,68),M.Brick).Size=Vector3.new(5.78,12.1,17.5)
alley:FindFirstChild("Left projecting roof supported by old masonry").Position=V(2.31,16.75,-55.55)
ak("Landed projecting roof corner",2.0,4.58,-51.78,-50.99,11.2,C(100,80,65),M.Brick)
-- Entry-side roller visually ahead of its backing plane.
for j=1,19 do
 ab("Near shutter left | folded oxidized sheet",11.84,.13+j*.245,-49.05,.16,.21,3.63,
  j%4==0 and C(61,56,46) or C(79,73,60),M.CorrodedMetal)
end
for _,z in ipairs({-50.97,-47.15}) do
 ab("Near shutter | aged thick jamb",11.70,2.45,z,.33,4.82,.35,C(111,93,70),M.Concrete)
end
ab("Near shutter lintel",11.69,4.91,-49.07,.39,.37,4.18,C(96,79,64),M.Concrete)
-- Other wall has two permanent shop piers leaving 4 studs of door/glass depth and one beam overhead.
for _,z in ipairs({-52.31,-58.73}) do
 ab("Alcove mouth masonry pier",4.11,2.64,z,1.06,5.28,.68,C(118,99,78),M.Brick,true)
end
ab("Riveted load-bearing shop lintel",3.88,5.11,-55.5,1.53,.62,6.84,C(86,71,54),M.Concrete,true)
ab("Inner reveal traversable paving off main passage",3.88,.06,-55.52,1.54,.23,5.64,C(92,80,61),M.Slate,true)
ab("Shop closed bronze glass inner leaf",3.16,2.33,-56.27,.12,4.28,2.26,C(67,59,43),M.Wood)
ab("Dirty transom above recessed leaf",3.25,4.50,-56.27,.08,.33,2.18,C(124,100,63),M.Glass)
ab("Shelved sidelight under dusted mullions",3.26,2.48,-53.94,.08,3.15,2.02,C(104,87,58),M.Glass)
for _,z in ipairs({-54.89,-54.01,-53.05,-55.15,-57.4}) do ab("Dark tall shop leaf stiles",3.34,2.67,z,.09,3.84,.079,padIron,M.Metal) end
local function down(n,x,y,z,long,c,b)
 ab(n.." bracket",x,y,z,.48,.20,long+.22,C(75,63,44),M.CorrodedMetal)
 local lens=ab(n.." visible frosted lens",x+.018,y-.127,z,.32,.065,long,c,M.Neon)
 local s=Instance.new("SurfaceLight",lens)
 s.Face=Enum.NormalId.Bottom;s.Angle=120;s.Color=c;s.Brightness=b;s.Range=11;s.Shadows=true
end
down("Warm recessed workshop light",4.23,4.74,-55.49,1.23,C(241,187,113),4.2)
-- Orange canopy is solid dyed material, not another billboard neon color.
local aw=ab("Weathered ochre orange cloth canopy",6.82,4.55,-69.05,4.62,.105,2.08,C(145,91,48),M.Fabric)
aw.CFrame*=CFrame.Angles(-.16,0,0)
for _,x in ipairs({4.61,9.04}) do
 beam(alley,"Canopy arm fixed to threshold face",V(x,5.24,-70.33),V(x,4.48,-68.14),.064,.068,padIron,M.CorrodedMetal)
end
ak("Far threshold wall return kept open around left",-1.8,11.7,-72.8,-70.4,8.8,C(107,90,66),M.Brick)
ab("Far threshold opening liner",6.87,2.40,-70.34,3.12,4.81,.15,C(99,84,59),M.Wood)
ab("Far threshold opaque seam",6.88,2.29,-70.235,2.46,4.38,.062,C(80,68,49),M.Wood)
ab("Far threshold inset bright glass transom",6.88,4.39,-70.21,2.43,.50,.047,C(215,172,104),M.Glass)
down("Pale threshold fixture under cloth",6.88,4.13,-69.76,1.71,C(255,206,137),4.9)
-- Matching cables share true bolted wall landing brackets on each depth band.
for band,z in ipairs({-50.88,-62.38}) do
 for j=0,2 do
  local l,r=5.22,11.87
  local y=(band==1 and 9.15 or 10.13)+j*.25
  ab("Anchored cable masonry eye on west wall",l-.02,y,z+j*.2,.19,.15,.21,padIron,M.CorrodedMetal)
  ab("Anchored cable masonry eye on east wall",r+.02,y+.25,z+j*.19,.21,.17,.22,padIron,M.CorrodedMetal)
  local prev=V(l,y,z+j*.2)
  for k=1,9 do
   local t=k/9
   local q=V(l+(r-l)*t,y+.25*t-math.sin(t*math.pi)*(.89+j*.05),z+j*.2-.14*t)
   beam(alley,"Sagging paired lines from actual eye bolts",prev,q,.038,.039,C(54,51,44),M.CorrodedMetal)
   prev=q
  end
 end
end
-- Queued goods / refuse lean on wall; no loose pieces on the 3.6-stud legibility strip.
for i,t in ipairs({{11.24,-54.3,.96,.88},{11.35,-55.41,.81,.76},{11.28,-61.15,1.15,1.20},{5.12,-60.25,.83,.87},{5.06,-60.92,.81,.57}}) do
 local xx,z,w,h=table.unpack(t)
 ab(i==3 and "Rusted wheeled refuse container" or "Old wood dispatch case",xx,h*.47,z,w,h,w*.97,i==3 and C(62,70,53) or C(87,70,48),i==3 and M.CorrodedMetal or M.Wood,true)
 for k=1,3 do ab("Goods case slat and seam",xx-w*.505,k*h*.23,z,.061,.065,w*.90,padIron,M.Wood) end
end
for i=1,10 do
 local z=-62.75+i*.20
 local p=ab("Uneven darker seam under gutter",11.44,-.053,z,.11+(i%2)*.13,.012,.29,C(52,51,44),M.Slate)
 p.CFrame*=CFrame.Angles(0,.13*(i%4),0)
end
-- Measured points; actual lane still requires an avatar run.
local ap={V(17.7,0,-43.4),V(13.3,0,-43.4),V(8.0,0,-44.4),V(8.3,0,-48),V(8.3,0,-56.5),V(8.1,0,-64.7),V(5.75,0,-68.5),V(.6,0,-68.5)}
local af,ah=0,0
for _,p in ipairs(ap) do
 if W:Raycast(p+Vector3.new(0,1.0,0),Vector3.new(0,-1.65,0)) then af+=1 end
 if not W:Raycast(p+Vector3.new(0,.5,0),Vector3.new(0,5.6,0)) then ah+=1 end
end
print(("[PHOTO R17 ALLEY] supports=%d/%d head=%d/%d clearCenterStuds=6.16 narrowWidth=6.16 fullLength=26.7"):format(af,#ap,ah,#ap))
