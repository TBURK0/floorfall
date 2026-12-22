from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR13.server.luau').read_text(encoding='utf-8-sig')
old='  b("Continuous reinforced floor with actual one-bay truncation where failed",x,y,(zA+zB)/2+toward,depth+.32,.40,span,boundary,M.Concrete,true)'
assert s.count(old)==1
s=s.replace(old,'''  local damagedLevel=mode==1 and (floor==3 or floor==4)
  if damagedLevel then
   -- Cut away the outer 2.1 studs across a single wet bay. Continuous core and both adjacent fields remain.
   local backX=front-2.37
   b("Ruin slab continuous rear behind loss", (xA+backX)*.5,y,(zA+zB)*.5,backX-xA+.08,.43,length,boundary,M.Concrete,true)
   local cutA=zA+.8+bayWidth*(floor==3 and .94 or .87)
   local cutB=zA+.8+bayWidth*(floor==3 and 2.20 or 2.06)
   local bands={{zA,cutA},{cutB,zB}}
   for _,t in ipairs(bands) do
    b("Structurally retained adjoining outer slab wing",(backX+front)*.5,y,(t[1]+t[2])*.5,front-backX+.29,.43,t[2]-t[1],boundary,M.Concrete,true)
   end
   for j=1,6 do
    local z=cutA+(cutB-cutA)*(j-.5)/6
    local dx=({.44,.91,.54,.29,1.22,.67})[j]+(floor==4 and .12 or 0)
    local endX=backX+dx
    local bite=b("Uneven chipped concrete tongue within withdrawn slab",backX+dx*.5,y-.012,z,dx+.09,.41+(j%2==1 and -.049 or 0),(cutB-cutA)/6-.018,boundary,M.Concrete,true)
    bite.CFrame*=CFrame.Angles(0,.018*(j-3.5),0)
    local tip=V(endX+.23,y-.05-.03*j,z+.04*math.sin(j))
    lean("Exposed bar emerges from fractured substrate",V(endX-.14,y-.03,z),tip,.059,padIron,M.CorrodedMetal)
    lean("Clipped end of exposed concrete reinforcing bar",tip,V(endX+.32,y-.15-j*.077,z+.059*math.sin(j)),.049,padIron,M.CorrodedMetal)
   end
  else
   b("Continuous reinforced floor with actual one-bay truncation where failed",x,y,(zA+zB)/2+toward,depth+.32,.40,span,boundary,M.Concrete,true)
  end''')
old='   f("Visible slab edge cement and patch",zMid+toward,y+.27,.21,span,.31,mode==1 and boundary or shell,M.Concrete,.132)'
assert s.count(old)==1
s=s.replace(old,'''   if damagedLevel then
    local a=zA+.8+bayWidth*.88;local c=zA+.8+bayWidth*2.20
    for _,t in ipairs({{zA,a},{c,zB}}) do f("Surviving slab fascia on both sides of connected damage",(t[1]+t[2])*.5,y+.25,.21,t[2]-t[1],.29,boundary,M.Concrete,.132) end
   else f("Visible slab edge cement and patch",zMid+toward,y+.27,.21,span,.31,mode==1 and boundary or shell,M.Concrete,.132) end''')
old='   f("Healthy continuous front beam lintel",zMid+toward,y+rise-.36,.43,span,.69,boundary,M.Concrete,-.01)'
assert s.count(old)==1
s=s.replace(old,'''   if mode==1 and (floor==2 or floor==3) then
    local q=zA+.8+bayWidth*.88;local r=zA+.8+bayWidth*2.20
    for _,t in ipairs({{zA,q},{r,zB}}) do f("Fracture follows missing outer fascia between two bearing lines",(t[1]+t[2])*.5,y+rise-.36,.43,t[2]-t[1],.69,boundary,M.Concrete,-.01) end
   else f("Healthy continuous front beam lintel",zMid+toward,y+rise-.36,.43,span,.69,boundary,M.Concrete,-.01) end''')
old='upper({"Reverse stepped additions, upright on stair flank", -11.1,6.45,-38.6,-22.6,36.10,2,0})'
assert s.count(old)==1
s=s.replace(old,old+'''
upper({"Set-back reverse operations flank behind the dark cut", -18.1,3.8,-89.2,-69.3,.09,5,0})
upper({"Offset rear service shoulder has a true sidewall", -21.1,1.2,-110,-90.0,.09,4,2})
hp("Quiet opposing loading core terminates reverse horizon without a front card",72.3,11.1,-90.8,28,22.2,20.3,darkConcrete,M.Concrete,true)
hp("Tapered far access plant wing",70.4,14.49,-96.32,12.3,7.02,9.67,shell,M.Concrete,true)
''')
old='for _,t in ipairs({{14.26,40.93,17.57,17.8}'
assert s.count(old)==1
s=s.replace(old,'for _,t in ipairs({{14.26,40.93,17.57,17.8},{12.63,20.39,23.12,15.9},{12.87,15.28,27.08,11.9}')
s=s.replace('PHOTO R13','PHOTO R14')
(p/'RouteR14.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r13.py').read_text(encoding='utf-8-sig').replace('R13','R14')
(p/'build_place_r14.py').write_text(b,encoding='utf-8')

