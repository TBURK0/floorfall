from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR15.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
# A single grounded service-lane return and gentle far-road continuation, no near mass edits.
ch('upper({"Set-back reverse operations flank behind the dark cut", -18.1,3.8,-89.2,-69.3,.09,5,0})','''upper({"Set-back reverse operations flank behind the dark cut", -18.1,3.8,-89.2,-69.3,.09,5,0})
upper({"Older reverse service return follows distant west curb", -4.8,19.72,-135.0,-98.4,.09,4,2})
walkSegment("Reverse curb return sidewalk remains below old loading dock",17.75,7.50,-139,-38)
curbSegment("Reverse dirt and curb line",21.46,-142,-38)
grade("South service return has gently rolling asphalt beyond the curb",37,31.2,-342,-143,7.85,-.117,C(82,88,77),M.Asphalt)
box(geo,"Distant south service continuation behind atmospheric forms",37,7.447,-397,67,.81,110,C(91,96,87),M.Asphalt,true)''')
# Curb water is now a few footprint-scale patches under original drains; no repeated blue ellipses.
a=s.index('for i=1,26 do\n local side=')
b=s.index('for i=1,14 do',a)
s=s[:a]+'''for _,drain in ipairs({{21.90,-17.1},{21.93,15.4},{21.94,43.1},{52.02,36.4}}) do
 local x,z=table.unpack(drain)
 for j=1,3 do
  local q=x+(j-2)*.16
  local r=z+(-.28+j*.27)
  local p=box(detail,"Dark uneven drainage water at catch basin",q,-.121,r,.009,.20+(j%2)*.09,.50+j*.15,
   C(52,57,50),M.SmoothPlastic)
  p.Shape=Enum.PartType.Cylinder;p.CFrame*=CFrame.Angles(0,0,math.pi/2)
  p.Reflectance=.053;p.Transparency=.25;p.CastShadow=false
 end
end
'''+s[b:]
a=s.index('for i=1,11 do\n local x=25+i*2.31')
b=s.index('\nfor i=1,26 do',a) if 'for i=1,26 do' in s[a:] else s.index('\nfor _,drain in ipairs',a)
s=s[:a]+s[b:]
a=s.index('for i,t in ipairs({{21.93,-9.4,1.4}')
b=s.index('-- Sheltered first-floor walls',a)
s=s[:a]+'''-- Damp at working practicals remains; no scatter of cyan road blobs.
'''+s[b:]
# Original A glass lies at 14-.52; stiles lie streetward. Nest cloth within the lower original jamb and keep nearby dark rooms.
needle='-- Replace the two identical gates by an unambiguous service threshold'
ch(needle,'''-- In a handful of original sash boxes only; the altered plane is behind the sash-bar fronts.
for _,t in ipairs({{-10.69,9.93,1.01,4.48,C(85,79,65)},
 {-7.94,10.81,.53,2.75,C(66,68,56)},
 {-5.66,10.56,.71,3.25,C(75,71,58)},
 {7.18,16.81,1.34,4.44,C(64,65,54)}}) do
 local z,y,w,h,color=table.unpack(t)
 local p=box(detail,"Old drawn inner cloth visible behind sash stiles",13.508,y,z,.024,h,w,color,M.Fabric)
 p.CastShadow=false
 for k=1,4 do
  local q=box(detail,"Uneven curtain draw folds stop at the frame",13.529,y,z-w*.47+k*w*.18,.022,h*.97,w*.055,
   color:Lerp(C(51,52,41),.26),M.Fabric)
  q.CastShadow=false
 end
end
'''+needle)
s=s.replace('PHOTO R15','PHOTO R16')
(p/'RouteR16.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r15.py').read_text(encoding='utf-8-sig').replace('R15','R16')
(p/'build_place_r16.py').write_text(b,encoding='utf-8')

