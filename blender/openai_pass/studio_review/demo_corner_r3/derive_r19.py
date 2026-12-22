from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR18.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('  box(geo,"Loading wall under two feet",9.9,.43,s[1]+2,.64,.86,14,C(92,83,66),M.Brick,true)', """  box(geo,"Loading wall north end short of throat",9.9,.43,-38.65,.64,.86,2.08,C(92,83,66),M.Brick,true)
  box(geo,"Loading wall south end short of throat",9.9,.43,-47.92,.64,.86,4.13,C(92,83,66),M.Brick,true)""")
ch('{91,33,34}','{91,33,11}')
ch('65.6,33.1,85.16','65.6,29.17,85.16')
ch('65.58,35.42,85.16','65.58,31.59,85.16')
ch('70.75,35.04,97.23','70.75,31.08,97.23')
ch('-- East-facing true turn off the primary feed.', '''-- One grounded masonry splice with recessed, narrower windows. Preserve bearings; break up gross prefab grid.
local blockStart,blockEnd=78.3,102.5
for level=0,4 do
 local y=.08+5.04*level
 if level<3 then
  hp("Retrofit masonry shoulder behind load piers",12.7,y+2.56,(blockStart+blockEnd)*.5,.95,4.89,blockEnd-blockStart,C(101-level*5,85-level*2,68-level),level==1 and M.Brick or M.Concrete,true)
  hp("Weathered belt over older occupied shoulder",13.41,y+4.86,90.40,1.47,.35,24.4,C(122,108,87),M.Sandstone)
  for j,delta in ipairs({.92,4.4,7.89,13.96,17.52,21.18}) do
   local z=blockStart+delta
   hp("Cut-in return in older masonry shoulder",13.38,y+2.44,z,.63,2.82,1.89,C(82,77,62),M.Brick)
   hp("Deep and narrow shoulder window set behind masonry",13.71,y+2.55,z,.048,2.33,1.42,C(55+j%2*9,59+j%3*5,49+j%3*4),M.SmoothPlastic)
   hp("Notched limestone sill at existing floor",13.85,y+1.28,z,.88,.139,2.08,C(109,103,83),M.Limestone)
   hp("Vertical sash within older shoulder opening",13.76,y+2.53,z+(j%2)-.5,.15,2.24,.082,padIron,M.Metal)
  end
 elseif level==3 then
  hp("Physically supported parapet above occupied masonry shoulder",14.87,y+.38,91.06,.68,.95,23.31,C(95,89,72),M.Brick,true)
  hp("Shoulder cap sheds rain onto old limewalk",14.90,y+.91,91.06,.91,.16,23.39,C(118,105,83),M.Limestone)
 end
end
-- Period utility junk pocket with angled landing and readable wheel geometry, away from the tested path.
local junk=Instance.new("Model",habitat);junk.Name="Stripped utility runabout against the rail lot"
local carCF=CFrame.new(V(48.27,.12,82.15))*CFrame.Angles(0,.18,0)
local function cj(n,x,y,z,w,h,d,c,m,collide)
 local v=box(junk,n,0,0,0,w,h,d,c,m,collide)
 v.CFrame=carCF*CFrame.new(x,y,z)
 return v
end
local paint=C(117,97,77)
cj("Old chassis bottom crossmember",0,.46,0,3.22,.27,6.32,padIron,M.CorrodedMetal,true)
cj("Aged faded hood",0,1.23,1.95,2.9,.25,2.43,paint,M.Metal)
cj("Rear trunk retains hinge crease",0,1.16,-2.20,3.00,.26,1.76,C(109,91,75),M.Metal)
cj("Deep shadow seat tub",0,1.04,-.21,2.51,1.07,2.55,C(57,56,47),M.SmoothPlastic)
cj("Car roof lands on sloped stiles",0,2.08,-.10,2.40,.16,2.11,paint,M.Metal)
for _,q in ipairs({-1,1}) do
 cj("Parted steel upper sill",q*1.3,.985,0,.30,.39,6.09,paint,M.Metal)
 for k,z in ipairs({-2.14,2.04}) do
  local w=cj("Browned rubber on rim",q*1.43,.52,z,.38,1.12,1.12,C(53,51,46),M.SmoothPlastic)
  w.Shape=Enum.PartType.Cylinder
  local m=cj("Recessed oxidized hub",q*1.63,.52,z,.08,.62,.62,C(86,80,68),M.CorrodedMetal);m.Shape=Enum.PartType.Cylinder
 end
 beam(junk,"Sloped metal post supports roof and screen",carCF*Vector3.new(q*1.25,1.17,1.37),carCF*Vector3.new(q*1.07,2.06,.85),.124,.133,padIron,M.Metal)
 beam(junk,"Rear pitched post stays connected to tub",carCF*Vector3.new(q*1.25,1.08,-1.44),carCF*Vector3.new(q*1.07,2.06,-.98),.118,.128,padIron,M.Metal)
end
-- East-facing true turn off the primary feed.''')
ch('for band,z in ipairs({-49.18,-54.44,-62.38})','for band,z in ipairs({-54.0,-59.9,-64.2})')
ch('local l,r=(band==1 and 4.43 or 5.22),11.87','local l,r=5.22,11.87')
ch('local y=(band==1 and 9.15 or 11.15)+j*.25','local y=(band==1 and 8.66 or (band==2 and 10.21 or 10.54))+j*.25')
ch('C(145,91,48),M.Fabric','C(168,96,48),M.Fabric')
ch('aw.CFrame*=CFrame.Angles(-.16,0,0)','''aw.CFrame*=CFrame.Angles(-.16,0,0)
ab("Visible ochre canvas front valance across iron front bar",6.82,4.40,-68.0,4.64,.27,.106,C(155,92,49),M.Fabric)
ab("Dirt collected at canopy hem",6.82,4.282,-67.945,4.63,.047,.034,C(111,70,44),M.Fabric)''')
ch('j%4==0 and C(61,56,46) or C(79,73,60),M.CorrodedMetal','j%4==0 and C(69,65,55) or C(84,80,70),M.Metal')
ch('-- Measured points; actual lane still requires an avatar run.', '''-- Foreground scale: neutral smoother structural coating next to original lime and two smaller old materials.
for _,a in ipairs({
 {4.49,-46.23,1.02,7.75,C(103,99,83),M.Concrete},{4.51,-47.61,.28,8.76,C(81,81,68),M.Concrete},
 {11.827,-53.73,2.78,5.29,C(97,93,77),M.Plaster},{11.827,-57.47,2.10,5.29,C(94,90,74),M.Plaster},
 {11.834,-60.59,.46,7.62,C(80,77,68),M.Concrete},{4.43,-60.81,.61,7.55,C(83,78,62),M.Concrete}
}) do
 local x,z,w,h,c,m=table.unpack(a)
 ab("Later utility plaster panels break continuous brick field",x,h*.5,z,.05,h,w,c,m)
end
-- Near right wall gets a compact dispatch shutter, tied to its own frame and sill.
ab("Dispatch shutter head attached to brick wing",4.48,4.42,-49.95,.77,.19,1.92,C(102,83,62),M.Concrete)
for i=1,7 do ab("Small dispatch shutter corrugations",4.50,2.16+i*.29,-49.95,.106,.237,1.43,C(84+i*2,76+i,63+i),M.Metal) end
for _,z in ipairs({-50.82,-49.09}) do ab("Narrow dispatch bay wood post",4.66,2.37,z,.44,4.45,.075,C(67,62,49),M.Wood) end
ab("Old dispatch hatch sill",4.81,2.19,-49.95,.60,.16,1.58,C(74,68,52),M.Wood)
-- Use one old fan head / riser utility band at naturally sheltered heights.
for i,t in ipairs({{11.84,-54.8,7.2,-1},{5.21,-56.59,9.09,1},{5.23,-61.1,11.46,1}}) do
 local x,z,y,q=table.unpack(t)
 ab("Bracketed alley air handler stops at masonry",x+q*.31,y,z,.61,.92,1.18,C(103,94,74),M.Concrete)
 ab("Dark air handler void behind screen",x+q*.63,y,z,.058,.69,.89,padIron,M.Metal)
 for k=1,8 do
  ab("Real grille across old air handler cavity",x+q*.677,y,z-.45+k*.105,.045,.68,.028,C(105,100,75),M.Metal)
 end
 for _,d in ipairs({-.44,.44}) do beam(alley,"Air handler mount returns into wall",V(x,y-.73,z+d),V(x+q*.54,y-.475,z+d),.068,.077,padIron,M.Metal) end
end
-- Measured points; actual lane still requires an avatar run.'''.replace('M.Plaster','M.Concrete'))
s=s.replace('PHOTO R18','PHOTO R19')
(p/'RouteR19.server.luau').write_text(s,encoding='utf-8')
(p/'build_place_r19.py').write_text((p/'build_place_r18.py').read_text(encoding='utf-8-sig').replace('R18','R19'),encoding='utf-8')
