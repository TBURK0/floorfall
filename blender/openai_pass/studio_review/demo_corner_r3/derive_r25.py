from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR24.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch('local j0,j1=near1-len*.51,near1-len*.12','local j0,j1=near1-len*.65,near1-len*.29')
ch('ab("Low aluminum service liner inboard of new jamb"', 'ab("Low aluminum service liner inboard of new jamb"')
ch('ab("Concrete rebuilt threshold and drip edge",nearFront-.25,.24,(j0+j1)/2,.47,.34,j1-j0,C(95,85,69),M.Limestone)','''ab("Concrete rebuilt threshold and drip edge",nearFront-.25,.24,(j0+j1)/2,.47,.34,j1-j0,C(95,85,69),M.Limestone)
local bayMid=(j0+j1)*.5
for _,z in ipairs({j0+.09,j1-.09}) do
 ab("Tall worn timber jamb deep inside rebuilt entrance",nearFront-.30,2.70,z,.26,4.33,.118,C(75,62,49),M.Wood)
end
ab("Recessed lower service leaf",nearFront-.359,1.93,bayMid-.31,.074,2.72,1.12,C(81,71,58),M.Wood)
ab("Closed inset sash with visible slender meeting frame",nearFront-.345,3.61,bayMid-.31,.047,.63,1.10,C(62,64,52),M.Glass)
ab("Aged wall-mounted dispatch intercom plate",nearFront+.025,2.02,j1+.19,.065,.33,.24,C(92,85,66),M.Metal)
local poleX=nearFront+.73
local poleZ=j0+(j1-j0)*.27
local ht=7.28
local post=ab("Traditional pipe mast on near right paving outside central lane",poleX,ht*.50,poleZ,ht,.113,.113,C(63,69,58),M.Metal)
post.Shape=Enum.PartType.Cylinder;post.CFrame*=CFrame.Angles(0,0,math.pi/2)
local boot=ab("Rusted mains pipe boot seated in repair mortar",poleX,.34,poleZ,.68,.18,.18,C(73,69,52),M.CorrodedMetal)
boot.Shape=Enum.PartType.Cylinder;boot.CFrame*=CFrame.Angles(0,0,math.pi/2)
for _,h in ipairs({1.15,3.96,6.27}) do
 ab("Near mast stand-off brace returns to wall",nearFront+.32,h,poleZ,.77,.09,.13,C(80,74,57),M.CorrodedMetal)
 local clip=ab("Metal mast clamp above brace",poleX,h,poleZ,.11,.149,.149,C(86,78,57),M.Metal)
 clip.Shape=Enum.PartType.Cylinder;clip.CFrame*=CFrame.Angles(0,0,math.pi/2)
end
-- Tiny first-level storage Juliet remains attached and doesn't occupy ground clearance.
ab("Short upper balcony slab seated across the same lintel bay",nearFront+.21,6.32,bayMid,.83,.23,j1-j0-.26,C(96,91,76),M.Concrete)
ab("Weathered upper window recessed past balcony line",nearFront+.027,7.43,bayMid,.056,1.59,1.76,C(51,55,48),M.SmoothPlastic)
ab("Short balcony outer iron bar",nearFront+.60,7.10,bayMid,.092,.092,j1-j0-.33,C(69,67,50),M.CorrodedMetal)
for k=1,5 do
 ab("Short balcony pickets seated into sole plate",nearFront+.60,6.75,j0+.12+k*(j1-j0-.27)/6,.061,.72,.060,C(69,67,50),M.CorrodedMetal)
end''')
s=s.replace('PHOTO R24','PHOTO R25')
(p/'RouteR25.server.luau').write_text(s,encoding='utf-8')
(p/'build_place_r25.py').write_text((p/'build_place_r24.py').read_text(encoding='utf-8-sig').replace('R24','R25'),encoding='utf-8')
