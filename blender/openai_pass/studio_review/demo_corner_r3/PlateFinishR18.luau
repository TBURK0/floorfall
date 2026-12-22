 local function band(n,x,y,z,sx,sy,sz,c,m,solid) return ab(n,x,y,z,sx,sy,sz,c,m,solid) end
 -- An actual lane between one raised curb and one patched gutter; extra corners are off the avatar polyline.
 ab("Alley asphalt worn nearly to stone base",8.17,-.071,-55.84,5.28,.028,22.15,C(60,58,51),M.Asphalt,true)
 for j,z in ipairs({-47.70,-52.07,-56.59,-60.66,-65.00}) do
  local ls=({3.43,4.20,4.67,3.31,4.80})[j]
  band("Worn west stone curb with width changes",5.54+(j%2)*.082,.065,z,.21,.252,ls,C(105+j*2,99+j,79+j),M.Limestone,true)
  band("Worn east concrete curb with uneven mends",10.79+(j%3)*.072,.043,z,.23,.222,ls,C(94+j,90+j,73+j),M.Concrete,true)
  band("Replaced square slab strip next to shop",4.83,.011,z,1.24,.137,ls,C(93+j*3,85+j,69+j),M.Concrete,true)
  band("East wall narrow raised goods strip",11.34,.006,z,.91,.121,ls,C(83+j*2,80+j,65+j),M.Slate,true)
 end
 -- High narrow faces retain alternating masonry/plaster depth with no broad flat repeat.
 for i,t in ipairs({{11.85,8.25,-50.6,2.63,.50},{11.84,13.41,-55.18,3.25,.71},{11.83,10.11,-61.52,2.3,.43},
                    {5.21,11.2,-47.4,2.76,.61},{5.22,14.4,-54.3,3.02,.53},{5.23,9.4,-59.56,2.51,.42}}) do
  local x,y,z,w,d=table.unpack(t)
  local sign=i<=3 and -1 or 1
  band("Projecting sill reinforces inhabited floor datum",x+sign*d*.5,y-.95,z,d,.18,w+.47,C(102,96,76),M.Concrete)
  band("Narrow quiet weathered plaster frame",x+sign*.05,y+.01,z,.16,1.90,w,C(99,92,74),M.Concrete)
  band("Muted split windows in dark setting",x+sign*.145,y+.06,z,.076,1.48,w-.33,C(45+i*2,48+i*2,43+i),M.SmoothPlastic)
  band("Window repair blind over one half",x+sign*.19,y+.08,z-w*.19,.047,1.45,w*.36,C(81+i*2,73+i,54+i),M.Fabric)
  band("Old meeting rail between window panes",x+sign*.23,y+.05,z,.075,.092,w-.42,padIron,M.Metal)
  band("Vertical drain return down from old metal drip",x+sign*.10,y-1.55,z+w*.49,.083,1.14,.12,C(62,60,48),M.CorrodedMetal)
 end
 for _,t in ipairs({{11.87,-47.0,7.68,-1},{11.87,-59.3,11.0,-1},{5.24,-60.19,14.55,1},{4.43,-51.19,9.75,1}}) do
  local x,z,y,q=table.unpack(t)
  local color=C(65,70,59)
  local p=ab("Old sewer downpipe from wet roof shoulder",x+q*.095,y*.52,z,.25,y*.91,.25,color,M.Metal)
  p.Shape=Enum.PartType.Cylinder
  p.Size=Vector3.new(y*.91,.20,.20);p.CFrame*=CFrame.Angles(0,0,math.pi/2)
  for k=1,4 do
   ab("Pipe clamp anchors to building",x+q*.10,k*y/5+.2,z,.29,.11,.30,C(83,80,65),M.CorrodedMetal)
  end
  band("Soot below drain darkens local masonry",x+q*.015,y-.85,z+.11,.025,1.3,.49,C(61,62,50),M.Concrete).Transparency=.34
 end
 -- Right storefront's canopy is worn cotton on short physical brackets, and the bright threshold remains through the cut.
 local shopcloth=ab("Projecting right shop charcoal canvas edge",4.82,4.51,-54.86,1.31,.091,3.70,C(102,70,52),M.Fabric)
 shopcloth.CFrame*=CFrame.Angles(0,0,-.19)
 for _,z in ipairs({-53.07,-56.69}) do
  beam(alley,"Shop canopy thin anchored bracket",V(4.57,4.72,z),V(5.43,4.38,z),.04,.059,padIron,M.CorrodedMetal)
 end
 -- Counter/table gives the warm recess a genuine use; cabinet shuts off entry into the unfinished interior.
 band("Low used shop dispatch counter",3.91,1.15,-54.31,.64,.13,1.69,C(102,79,53),M.Wood,true)
 for i=1,4 do
  band("Individual tobacco-toned tins in the counter bay",3.89+(i%2)*.13,1.38,-54.82+i*.28,.10+i*.017,.28+(i%2)*.16,.13,C(109+i*7,90+i*5,62),M.Metal)
 end
 for _,t in ipairs({{11.30,-57.1},{5.16,-63.74},{11.22,-47.1},{5.09,-58.9}}) do
  local x,z=table.unpack(t)
  for i=1,4 do
   local p=ab("Layered debris below threshold not across aisle",x-(i%2)*.15,.030+i*.023,z+i*.12,.19+i*.055,.041+i*.02,.14+i*.034,C(82+i*3,77+i*4,61+i),i%2==0 and M.Slate or M.Brick)
   p.CFrame*=CFrame.Angles(0,(i-3)*.37,0)
  end
 end
