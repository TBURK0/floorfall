from pathlib import Path
p=Path(__file__).parent
s=(p/'RouteR12.server.luau').read_text(encoding='utf-8-sig')
def ch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
ch(' if lived then\n      f("Real curtain panel',' if lived then\n      f("Real curtain panel') if False else None
ch('local oldSlatFront=14-.49','local oldSlatFront=14-.49')
ch('local open=(mode==1 and floor>=Lv-2 and bay>=bays-2)','''local scar=(mode==1 and bay==2 and (floor==3 or floor==4))
    local open=(mode==1 and floor>=Lv-2 and bay>=bays-2) or scar''')
ch('f("Failure retained bottom wall nib",zm,y+.47,.50,bayWidth-.55,.64,darkConcrete,M.Concrete,-.18)','''f("Failure retained bottom wall nib",zm,y+.47,.50,bayWidth-(scar and 1.1 or .55),scar and .34 or .64,darkConcrete,M.Concrete,-.18)
     if scar and floor==3 then
      local edge=f("One dislodged rough ledge but bearing posts remain",zm-.51,y+1.22,.94,1.1,.45,C(89,90,72),M.Concrete,-.12)
      edge.CFrame*=CFrame.Angles(.12,-.10,.04)
      for j=1,4 do
       local start=V(front-.25,y+.41,zm-.42+j*.28)
       lean("Short sheared bar emerging from damaged plaster face",start,V(front+.35,y+.14-j*.035,zm-.42+j*.295),.051,padIron,M.CorrodedMetal)
      end
     end''')
ch('local signX,signY,signZ=16.03,8.72,19.45','''-- Aged service pipe follows visible wall bands. ACs sit on brackets, not arbitrary facade cards.
for _,q in ipairs({{11.42,20.0},{20.50,28.2},{25.59,44.3},{31.20,67.6},{36.24,30.2},{41.10,58.4}}) do
 local y,z=table.unpack(q)
 local a=xA
 local x= z<43.6 and 14.86 or 15.78
 hp("Sill-supported external compressor cabinet",x,y,z,1.05,1.16,1.72,C(100,101,84),M.Metal)
 hp("Compressor recessed grille with visible frame",x+.544,y+.04,z,.088,.80,1.36,C(58,64,49),M.Metal)
 for i=1,6 do hp("Recessed AC transverse louver",x+.599,y-.33+i*.105,z,.044,.044,1.20,padIron,M.CorrodedMetal) end
 for _,v in ipairs({-.63,.63}) do
  local u=z+v
  lean("Diagonal HVAC bracket visibly rooted in floor slab",V(x-.58,y-.79,u),V(x+.52,y-.47,u),.088,padIron,M.CorrodedMetal)
 end
 lean("Short downward condensate stub below unit",V(x+.05,y-.55,z+.55),V(x+.22,y-1.27,z+.55),.058,padIron,M.Metal)
end
for i,t in ipairs({{14.56,24.82,21.75,9.15},{15.36,29.5,65.95,18.97}}) do
 local x,y,z,d=table.unpack(t)
 local v=V(x,y,z)
 lean("Oxidized drain follows wall joint",v,V(x,y-d,z),.155,C(81,78,58),M.CorrodedMetal)
 for k=1,3 do hp("Metal backing for drain strap",x-.17,y-k*d/4,z,.40,.105,.25,C(84,78,57),M.CorrodedMetal) end
 lean("Drain outlet bends toward the damp ledge",V(x,y-d,z),V(x+.23,y-d-.24,z-.09),.126,C(81,78,58),M.CorrodedMetal)
end
local terraceRoof=54.40
hp("Roof-footed communications cabinet",7.48,terraceRoof+.77,8.91,2.03,1.55,1.47,C(86,90,70),M.CorrodedMetal)
lean("Bolted upper building antenna aerial",V(7.46,terraceRoof+.10,8.91),V(7.44,terraceRoof+5.91,8.91),.083,padIron,M.Metal)
for _,h in ipairs({4.14,4.79,5.34}) do
 lean("Thin antenna dipole",V(6.54,terraceRoof+h,8.92),V(8.34,terraceRoof+h+.13,8.92),.062,padIron,M.Metal)
end
local signX,signY,signZ=16.03,8.72,19.45''')
s=s.replace(' local a=xA\n','')
i=s.index(' local text=Instance.new("TextLabel",gui)',s.index('local signX'))
j=s.index('\nend\nlocal window=',i)
s=s[:i]+''' -- Invented glyphs assembled from four geometric modules; never depend on Unicode font fallback.
 local function line(x,y,dx,dy,width)
  local g=Instance.new("Frame",gui);g.AnchorPoint=Vector2.new(.5,.5)
  g.Position=UDim2.fromOffset(x+dx*.5,y+dy*.5)
  g.Size=UDim2.fromOffset(math.sqrt(dx*dx+dy*dy),width);g.Rotation=math.deg(math.atan2(dy,dx));g.BorderSizePixel=0
  g.BackgroundColor3=C(142,204,185);g.BackgroundTransparency=.12
 end
 for _,v in ipairs({{64,84,72,0},{64,84,0,69},{102,104,42,43},{64,153,49,0},
 {208,81,49,0},{257,81,0,83},{187,126,48,0},{190,127,18,36},
 {68,224,68,0},{136,224,0,47},{68,270,44,0},{80,239,0,46},
 {207,215,47,0},{207,215,-22,36},{252,216,-21,35},{228,252,0,33}}) do line(v[1],v[2],v[3],v[4],8) end'''+s[j:]
ch('local pool=Instance.new("SurfaceLight",optical);pool.Name="Observed blade spill cyan";pool.Face=Enum.NormalId.Bottom','''local pool=Instance.new("SurfaceLight",optical);pool.Name="Observed blade spill cyan";pool.Face=Enum.NormalId.Bottom
-- Thin, lapped mottled film joins the drain-side slab seams and lies in the actual practical pool.
for _,t in ipairs({{16.76,19.40,.58,1.37},{16.94,18.86,.73,.90},{17.02,19.78,.48,1.19},{16.73,20.41,.49,.79},
 {15.85,-7.42,.53,1.03},{15.53,-7.72,.80,.74},{16.21,-7.13,.49,.62}}) do
 local x,z,w,l=table.unpack(t)
 local film=hp("Thin puddle reflectivity response inside actual lamp catch",x,.011,z,.012,w,l,C(59,64,54),M.SmoothPlastic)
 film.Shape=Enum.PartType.Cylinder;film.CFrame*=CFrame.Angles(0,0,math.pi/2)
 film.Reflectance=.12;film.Transparency=.26;film.CastShadow=false
end''')
ch('local window=hp("Three warm frosted side-light panes in retained dark utility wing",14.17,12.26,20.87','local window=hp("Three warm frosted side-light panes in retained dark utility wing",14.37,12.26,20.87')
ch('local internal=hp("Real pale utility lamp reflector inside glass bay",14.229,12.61,20.87','local internal=hp("Real pale utility lamp reflector inside glass bay",14.409,12.61,20.87')
s=s.replace('PHOTO R12','PHOTO R13')
(p/'RouteR13.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r12.py').read_text(encoding='utf-8-sig').replace('R12','R13')
old="assert '[PHOTO R13 PERF]' in review.text"
new="""review.text=review.text.replace("local pins=", "axes[Enum.KeyCode.G]={V(46,68,-48),V(0,27,30),49}\\naxes[Enum.KeyCode.N]={V(22,5.65,10.2),V(15,8.15,20.5),49}\\nlocal pins=")
review.text=review.text.replace('if processed then return end', '''if processed then return end
 if key.KeyCode==Enum.KeyCode.L then
  local route=W:FindFirstChild("PhotoCornerRoute")
  local habitat=route and route:FindFirstChild("Floodgate megablock: brick plinth, infilled galleries, ruin and transfer")
  if habitat then
   local slot=habitat:FindFirstChild("Visible old cyan ballast slot on blade underside")
   local projector=slot and slot:FindFirstChildOfClass("SurfaceLight")
   if projector then
    projector.Enabled=not projector.Enabled
    for _,a in ipairs(habitat:GetChildren()) do
     if a:IsA("BasePart") and (a==slot or a.Name=="Controlled cyan emissive blade edge") then
      a.Material=projector.Enabled and Enum.Material.Neon or Enum.Material.Metal
     end
    end
    print("[PHOTO R13 PRACTICAL AB] cyan="..tostring(projector.Enabled))
   end
  end
 end''')
"""+old
assert b.count(old)==1
b=b.replace(old,new)
(p/'build_place_r13.py').write_text(b,encoding='utf-8')

