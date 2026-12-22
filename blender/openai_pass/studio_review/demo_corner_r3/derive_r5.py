from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR4.server.luau').read_text(encoding='utf-8-sig')
def swap(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
swap('local wip=(w-3)/4','''local bays=k%4==1 and 3 or (k%4==3 and 5 or 4)
 local wip=(w-3)/bays
 local rise=k%3==0 and 6.79 or (k%3==1 and 6.14 or 6.46)
 local plinth=k%3==0 and 1.48 or 1.22
 local massMat=k==8 and M.Brick or (k%3==1 and M.Concrete or M.Brick)''')
swap('box(geo,"Context backing shell "..k,x-facing*.45,h/2,z,14.8,h,w,dark,M.Brick,true)','box(geo,"Context backing shell "..k,x-facing*.45,h/2,z,14.8,h,w,dark,massMat,true)')
swap('local levels=math.floor((h-2)/6.4)','local levels=math.floor((h-2)/rise)')
swap('local bottom=tier*6.4+1.28\n  local wh=tier==0 and 3.12 or 3.25','local bottom=tier*rise+plinth\n  local wh=tier==0 and (k%4==1 and 3.58 or 3.12) or (k%4==1 and 3.73 or 3.22)')
swap('for j=1,4 do\n   local u=-w/2+1.5+wip*(j-.5)','for j=1,bays do\n   local u=-w/2+1.5+wip*(j-.5)')
swap('f("Right end bearing pier",w/2-.75,(bottom+top)/2,-.34,1.5,wh,.70,dark,M.Brick,true)','f("End-corner bearing pier",w/2-.75,(bottom+top)/2,-.34,1.5,wh,.70,dark,massMat,true)')
s=s.replace('dark,M.Brick,true)', 'dark,massMat,true)').replace('dark,M.Brick)', 'dark,massMat)')
swap('f("Cap and drain edge",0,h-.25,.18,w+.21,.51,.8,stone,M.Concrete,true)','''f("Cap and drain edge",0,h-.25,.18,w+.21,.51,.8,stone,M.Concrete,true)
 if k%3~=2 then
  f("Deep top cornice shadow line",0,h-.91,.075,w+.23,.23,.67,C(63,62,53),M.Concrete)
  f("Continuous stone floor datum",0,rise-.12,.02,w+.10,.23,.39,stone,M.Concrete)
  for _,hand in ipairs({-1,1}) do
   f("Joined end pier relief",hand*(w*.5-.38),h*.47,.034,.60,h*.94,.16,dark,massMat)
  end
 end''')
swap('f("Recessed sash glass",u+wip*.16,(bottom+top)/2,-.79,wip*.66,wh,.09,C(46+(j+k)%3*8,52+(j+k)%3*5,46),M.SmoothPlastic)','''local g=((j+2*tier+3*k)%7)
   f("Recessed sash glass",u+wip*.16,(bottom+top)/2,-.79,wip*.66,wh,.09,C(37+g*4,43+g*4,39+g*3),M.SmoothPlastic)
   if tier==0 and (j==2 and k%2==0) then
    f("Closed ground panel set behind the masonry",u+wip*.16,(bottom+top)/2,-.67,wip*.57,wh*.9,.10,C(53,56,49),M.Metal)
    f("Old panel head rail",u+wip*.16,top-.20,-.54,wip*.62,.17,.17,iron,M.Metal)
   end''')
swap('for y=5,h-2,5.7 do\n  box(detail,"Distant muted inset belt",x,y,z+(z>0 and -6.014 or 6.014),w*.83,.83,.06,C(75,81,73),M.Concrete)\n end','''local face=z+(z>0 and -6.02 or 6.02)
 local floor=3.7+i%3*.64
 local distantGlass=C(80,87,77)
 for y=floor,h-2,5.9+i%2*.30 do
  local bays=i%2==0 and 5 or 4
  for j=1,bays do
   local bx=x-w*.38+(j-1)*(w*.76/(bays-1))
   box(detail,"Muted distant opening",bx,y,face,w/(bays*2.17),1.94,.054,distantGlass,M.SmoothPlastic)
  end
 end
 box(detail,"Distant roof sill",x,h-.22,face,w+.17,.25,.26,cc,M.Concrete)''')
swap('p.Reflectance=(k==8 or k==9) and .05 or 0','''p.Reflectance=(k==8 and .067) or (k==9 and .019) or 0
 if k==8 then p.Color=C(42,50,47) end
 if k==9 then p.Color=C(62,66,56) end''')
swap('local x,z,y=14.65,-2.44,6.26','local x,z,y=14.66,-2.44,6.10')
swap('local light=Instance.new("SurfaceLight",lens)','''lens.CFrame=CFrame.lookAt(V(x+.05,y-.14,z),V(15.01,1.02,z-.21))
local light=Instance.new("SpotLight",lens)''')
swap('light.Color=C(244,224,164);light.Brightness=2.3;light.Range=12','light.Color=C(246,226,175);light.Brightness=4.1;light.Range=13')
swap('light.Angle=88;light.Shadows=true;light.Face=Enum.NormalId.Bottom','light.Angle=73;light.Shadows=true;light.Face=Enum.NormalId.Front')
swap('-- Sheltered first-floor walls collect organic growth', '''-- Capillary staining pools beneath the blocked shop threshold; stair and clear walk remain unaltered.
local zEnd=-3.47
local joint=box(detail,"Sill runoff wet band",14.59,.012,zEnd,1.16,.025,2.31,C(66,68,57),M.Concrete)
joint.CastShadow=false
for j=1,9 do
 local u=zEnd+rng:NextNumber(-1.03,.86)
 local dr=rng:NextNumber(.19,.65)
 local p=box(detail,"Dirty runoff raked from sill",14.57+dr*.5,.029,u,dr,.018,rng:NextNumber(.07,.24),C(57,60,48),M.Slate)
 p.CFrame*=CFrame.Angles(0,rng:NextNumber(-.25,.25),0);p.CastShadow=false
end
for j=1,6 do
 local z=-2.12-rng:NextNumber(.02,.13)
 local d=rng:NextNumber(.06,.17)
 box(detail,"Mortar and tar joining threshold",14.018,.18+j*.105,z,.042,d,rng:NextNumber(.09,.18),C(64,59,49),M.Brick).CastShadow=false
end
for i=1,12 do
 local xx=21.02-rng:NextNumber(0,.24)
 local y=rng:NextNumber(.021,.105);local z=-13.7+rng:NextNumber(-.49,.49)
 local o=box(detail,"Wind-packed gutter edge debris",xx,y*.5,z,rng:NextNumber(.06,.22),y,rng:NextNumber(.07,.26),
  i%3==0 and C(99,79,59) or C(71,68,51),i%3==0 and M.Brick or M.Slate)
 o.CFrame*=CFrame.Angles(0,rng:NextNumber(0,3.14),0)
end
-- Sheltered first-floor walls collect organic growth''')
swap('L.Ambient=C(116,114,108);L.OutdoorAmbient=C(116,121,115);L.ExposureCompensation=.05','L.Ambient=C(91,90,83);L.OutdoorAmbient=C(111,114,104);L.ExposureCompensation=.03')
swap('[PHOTO R4 ENGINE]','[PHOTO R5 ENGINE]')
(p/'RouteR5.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r4.py').read_text(encoding='utf-8-sig')
b=b.replace("Floorfall_Photo_Corner_R4.rbxlx","Floorfall_Photo_Corner_R5.rbxlx").replace("RouteR4.server.luau","RouteR5.server.luau").replace("[PHOTO R4 PERF]","[PHOTO R5 PERF]")
b=b.replace("task.delay(1.10,setCam,Enum.KeyCode.X)", """task.spawn(function() local char=P.Character or P.CharacterAdded:Wait();char:WaitForChild("Humanoid");task.wait(.5);setCam(Enum.KeyCode.X) end)""")
(p/'build_place_r5.py').write_text(b,encoding='utf-8')

