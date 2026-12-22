-- Pure deterministic description shared by Roblox client and the offline harness.
local Weather={}
Weather.RAIN_CAP=32
Weather.STEAM_CAP=4
Weather.MODES={off=true,reduced=true,standard=true}
local U=function() return Vector3.new(0,1,0) end
local function unit(x) return x-math.floor(x) end
local function smooth(x) return x*x*(3-2*x) end
local function pulse(x) return smooth(.5-.5*math.cos(x*math.pi*2)) end
local function seed(i,k) return unit(i*k+.1517) end
function Weather.describe(a,t,mode,out)
 assert(Weather.MODES[mode],"Unexpected motion mode")
 out=out or {rain={},steam={}}
 local on=mode~="off"
 local normal,street,origin=a.normal,a.street,a.origin
 local up=U()
 local reduced=mode=="reduced"
 local rainCount=on and (reduced and 8 or Weather.RAIN_CAP) or 0
 local steamCount=on and (reduced and 2 or Weather.STEAM_CAP) or 0
 for i=1,rainCount do
  local row=out.rain[i] or {}
  local depth=seed(i,.61803398875)
  local lateral=seed(i,.41421356237)
  local phase=unit(t*(.84+.55*seed(i,.2977))+seed(i,.7333)+depth*.41+lateral*.17)
  local length=.46+.67*seed(i,.5532)
  local x=6.32 + 6.95*depth + phase*.42
  local z=(lateral-.5)*19+phase*.26
  local floorY=origin.Y-(a.floorOffset or 1.75)
  local edge=smooth(math.max(0,math.min(1,math.min(depth,1-depth,lateral,1-lateral)*5)))
  local y=floorY+.95+(5.15+1.10*seed(i,.3817)+.95*edge)*(1-phase)
  row.position=Vector3.new(origin.X+x*normal.X+z*street.X,y,origin.Z+x*normal.Z+z*street.Z)
  row.alpha=(reduced and .10 or .265)*(.27+.73*edge)*math.min(1,phase*6,(1-phase)*7)
  row.length=length
  out.rain[i]=row
 end
 for i=rainCount+1,#out.rain do out.rain[i]=nil end
 local envelope=.13+.87*pulse(t/8.6)
 for i=1,steamCount do
  local row=out.steam[i] or {}
  local phase=unit(t/(3.1+i*.24)+(i-1)/Weather.STEAM_CAP)
  local breathe=math.sin(phase*math.pi)^2*envelope
  row.position=origin+normal*(.22+phase*.51)+up*(.1+phase*2.45)+street*(.19*math.sin(phase*3.7+i)*phase)
  row.alpha=(reduced and .054 or .10)*breathe
  row.width=.34+phase*.78
  row.height=.30+phase*.63
  out.steam[i]=row
 end
 for i=steamCount+1,#out.steam do out.steam[i]=nil end
 out.indicator=on and (reduced and .15 or (.14+.36*pulse(t/10))) or 0
 return out
end
return Weather

