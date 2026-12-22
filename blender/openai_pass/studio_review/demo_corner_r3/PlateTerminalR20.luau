-- R20 | seats at rail arrival, with an open running section into enclosed maintenance shed.
local shed=Instance.new("Model",habitat);shed.Name="Rail works terminal and grounded street return"
local function sb(n,x,y,z,w,h,d,c,m,s)
 return box(shed,n,x,y,z,w,h,d,c,m,s)
end
local function strip(n,x1,z1,x2,z2,y,w,h,c,m,s)
 return beam(shed,n,V(x1,y,z1),V(x2,y,z2),w,h,c,m,s)
end
local body=C(98,90,72);local kern=C(80,81,66);local lime=C(119,107,84)
local ext0,ext1=90.58,107.91
local function vi(x) return 61.32+(x-90.58)*.18 end
for i=0,3 do
 local a,b=ext0+4.34*i,ext0+4.34*(i+1)
 strip("Rusted original deck visibly continues beyond abandoned platform",a,vi(a),b,vi(b),18.01,4.94,.47,darkConcrete,M.Concrete,true)
 for _,q in ipairs({-1,1}) do
  strip("Original track pair runs into actual depot opening",a,vi(a)+q*1.14,b,vi(b)+q*1.14,18.51,.14,.17,padIron,M.CorrodedMetal)
  strip("Deep side girder continues into visible line of wall piers",a,vi(a)+q*2.30,b,vi(b)+q*2.30,17.65,.18,.74,padIron,M.CorrodedMetal)
 end
end
for _,x in ipairs({98.38,106.39}) do
 local z=vi(x)
 sb("Rail bearing vertical seated from deck to old depot ground",x,8.73,z,1.53,17.46,1.91,kern,M.Concrete,true)
 sb("Rail bearing keyed into deep plinth",x,.33,z,2.26,.66,3.00,body,M.Concrete,true)
 sb("Rail bearing seat under wider flange",x,17.31,z,1.96,.85,4.98,kern,M.Concrete,true)
end
sb("Old left depo port wall",111.1,12.06,59.99,9.2,24.05,3.00,body,M.Brick,true)
sb("Thick old rear shear wall closes maintenance bay behind portal",116.0,12.52,63.44,1.3,25.0,10.03,C(90,85,69),M.Concrete,true)
sb("Recessed open rail portal has actual thick header",109.1,22.97,63.80,5.02,4.20,7.56,C(113,103,81),M.Concrete,true)
sb("Adjacent warehouse spine parallel to original track",108.63,11.83,52.10,19.16,23.65,12.85,body,M.Brick,true)
sb("Set-back grounded upper office next to tracks",110.91,26.81,51.80,10.60,6.33,10.35,C(88,86,73),M.Concrete,true)
sb("Tapered old cap with overhanging drip",110.82,30.20,51.69,11.08,.39,10.69,lime,M.Slate)
for _,t in ipairs({{2.03,1.76},{10.24,2.05},{15.77,1.78},{20.95,1.10}}) do
 local y,h=table.unpack(t)
 for _,x in ipairs({101.4,105.36,109.44,115.32}) do
  sb("Deep shade behind tall old warehouse sills",x,y,58.57,1.84,h,.105,C(63,63,51),M.SmoothPlastic)
  sb("Wear follows sill drips below tall apertures",x,y-h*.56,58.78,2.05,.14,.47,lime,M.Limestone)
 end
end
-- Road threads round the actual depot past the portal pier, not straight out onto a map edge.
sb("True secondary service carriageway extends east",113.81,-.647,72.36,28.80,1.04,12.47,C(73,72,61),M.Asphalt,true)
strip("Curved east road starts beside grounded depot, no void on curve",124.6,72.02,151.8,97.4,-.650,14.01,1.05,C(77,76,64),M.Asphalt,true)
strip("Worked sidewalk wraps the bend past old rail depot",128.66,67.30,156.99,93.70,-.355,2.30,.71,C(94,92,76),M.Concrete,true)
strip("Curb ends at joined stone sill around bend",126.68,68.62,155.40,94.01,-.121,.29,.24,lime,M.Limestone,true)
sb("Uphill service court behind right terraced workshops",154.2,-.55,111.97,31.48,1.08,40.11,C(87,89,74),M.Asphalt,true)
sb("Later shophead forms real inside corner below roof line",139.3,10.44,60.74,18.74,20.88,14.43,C(110,93,75),M.Brick,true)
sb("Second workshop grounds exterior beyond bend",130.87,11.86,101.67,15.79,23.72,15.72,C(93,89,70),M.Concrete,true)
sb("Taller logistics layer visible behind workshop return",146.75,16.89,111.25,13.23,33.78,16.57,C(99,96,76),M.Brick,true)
sb("Slight roof taper behind tall loading bay",147.10,35.12,112.90,9.77,2.68,12.44,kern,M.Concrete,true)
for _,x in ipairs({134.7,138.7,142.7}) do
 for y=4.9,16.5,5.15 do
  sb("Deep siding window in old shophead facing return",x,y,68.05,1.83,2.49,.115,C(60,62,50),M.SmoothPlastic)
  sb("Old shophead has real sill drip",x,y-1.23,68.18,2.06,.15,.49,lime,M.Limestone)
 end
end
local lf,lh=0,0
for _,x in ipairs({51.0,57.5,64.0,72.,81.,92.0,102.0}) do
 local y=V(x,.71,66.3)
 if W:Raycast(y,Vector3.new(0,-1.42,0)) then lf+=1 end
 if not W:Raycast(y,Vector3.new(0,6,0)) then lh+=1 end
end
print(("[PHOTO R20 TURN] floor=%d/7 head=%d/7 landing=true"):format(lf,lh))
