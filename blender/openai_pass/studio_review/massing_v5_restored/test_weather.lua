-- Independent Weather.describe contract checks. Run with texlua v5_qa/test_weather.lua [module].
local checks=0
local function check(ok,msg) checks=checks+1; assert(ok,msg) end
local function finite(x) return type(x)=='number' and x==x and math.abs(x)<math.huge end
local V={}
local function vec(x,y,z) return setmetatable({X=x or 0,Y=y or 0,Z=z or 0},V) end
function V.__index(a,k)
 if k=='Magnitude' then return math.sqrt(a.X*a.X+a.Y*a.Y+a.Z*a.Z) end
 if k=='Unit' then return a.Magnitude>0 and a/a.Magnitude or vec() end
 if k=='Dot' then return function(l,r) return l.X*r.X+l.Y*r.Y+l.Z*r.Z end end
 if k=='Cross' then return function(l,r) return vec(l.Y*r.Z-l.Z*r.Y,l.Z*r.X-l.X*r.Z,l.X*r.Y-l.Y*r.X) end end
 if k=='Lerp' then return function(l,r,t) return l+(r-l)*t end end
end
function V.__add(a,b) return vec(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end
function V.__sub(a,b) return vec(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end
function V.__mul(a,b) if type(a)=='number' then a,b=b,a end; return vec(a.X*b,a.Y*b,a.Z*b) end
function V.__div(a,b) return a*(1/b) end
function V.__unm(a) return a*(-1) end
Vector3={new=vec,zero=vec(),xAxis=vec(1,0,0),yAxis=vec(0,1,0),zAxis=vec(0,0,1)}
function typeof(a) return getmetatable(a)==V and 'Vector3' or type(a) end
math.clamp=math.clamp or function(x,l,h) return math.min(h,math.max(l,x)) end
math.sign=math.sign or function(x) return x<0 and -1 or x>0 and 1 or 0 end
math.lerp=math.lerp or function(a,b,t) return a+(b-a)*t end
table.create=table.create or function(n,val) local t={};for i=1,n do t[i]=val end;return t end
table.clear=table.clear or function(t) for k in pairs(t) do t[k]=nil end end
table.freeze=table.freeze or function(t) return t end
local path=arg[1] or 'floorfall-v5-portable/src/shared/Weather.luau'
local function forbidden() error('Weather tried to access global RNG') end
math.random=forbidden;math.randomseed=forbidden
local loadModule,message=loadfile(path)
if not loadModule then io.stderr:write(message..'\n');os.exit(2) end
local W=loadModule()
check(type(W)=='table' and type(W.describe)=='function','Missing Weather.describe')
local frame={origin=vec(14.25,2.2,-6.7),normal=vec(1,0,0),street=vec(0,0,1)}
local function numeric(x,label,positive)
 check(finite(x) and (not positive or x>0),label..' is not finite/valid')
 return ('%.12g'):format(x)
end
local function bounded(x,label)
 check(finite(x) and x>=0 and x<=1,label..' is not in [0,1]')
 return numeric(x,label)
end
local function inspect(d,mode)
 check(type(d)=='table' and type(d.rain)=='table' and type(d.steam)=='table','Bad Weather.describe result')
 local sig={bounded(d.indicator,'indicator')}
 local counts={0,0}
 for ci,group in ipairs({d.rain,d.steam}) do
  local cap=ci==1 and 40 or 5
  check(#group<=cap,'Layer pool overflow: '..#group..' > '..cap)
  local seen={}
  for k,x in pairs(group) do
   check(type(k)=='number' and k%1==0 and k>=1 and k<=#group,'Non-dense/invalid pool index')
  end
  for _,o in ipairs(group) do
   check(type(o)=='table' and o.position~=nil,'Missing sample/position')
   local p=o.position
   local samp=table.concat({numeric(p.X,'X'),numeric(p.Y,'Y'),numeric(p.Z,'Z')},',')
   local a=bounded(o.alpha,'particle alpha')
   if o.alpha>0 then
    counts[ci]=counts[ci]+1
    check(not seen[samp..':'..a],'Duplicate active particle sample in same mode/frame')
    seen[samp..':'..a]=true
   end
   sig[#sig+1]=samp..':'..a
   if ci==1 then
    sig[#sig+1]=numeric(o.length,'rain length',o.alpha>0)
   else
    sig[#sig+1]=numeric(o.width,'steam width',o.alpha>0)
    sig[#sig+1]=numeric(o.height,'steam height',o.alpha>0)
   end
  end
  sig[#sig+1]=';'
 end
 if mode=='off' then
  check(counts[1]==0 and counts[2]==0 and d.indicator==0,'Off left active graphics')
 end
 return table.concat(sig,'|'),counts
end
local function make(t,mode)
 return inspect(W.describe(frame,t,mode),mode)
end
local sr,rr,ss,rs=0,0,0,0
local different={}
local steamSamples={}
local maxPool={0,0}
local times={0,.037,.18,.53,1.01,2.27,3.67,5.13,7.8,13.92,21.03,49.19,121.07,10000.4}
for _,t in ipairs(times) do
 local standard,cs=make(t,'standard')
 local reduced,cr=make(t,'reduced')
 local off=make(t,'off')
 check(standard==make(t,'standard'),'Standard timestamp changed after reduced/off')
 check(reduced==make(t,'reduced'),'Reduced timestamp changed after restart')
 check(off==make(t,'off'),'Off was not immediately repeatable')
 check(cr[1]<=cs[1] and cr[2]<=cs[2],'Reduced activates more samples than Standard')
 sr=sr+cs[1];rr=rr+cr[1];ss=ss+cs[2];rs=rs+cr[2]
 different[standard]=true
 local direct=W.describe(frame,t,'standard')
 maxPool[1]=math.max(maxPool[1],#direct.rain);maxPool[2]=math.max(maxPool[2],#direct.steam)
 steamSamples[table.concat((function()local r={};for _,x in ipairs(direct.steam) do if x.alpha>0 then r[#r+1]=tostring(x.position.Y)..'/'..tostring(x.alpha) end end;return r end)(),';')]=true
end
local function cardinality(t)local n=0;for _ in pairs(t) do n=n+1 end;return n end
check(cardinality(different)>=#times-1,'Standard timeline does not animate reproducibly')
check(cardinality(steamSamples)>=3,'Steam has no observable time progression')
check(sr>0 and ss>0,'Standard failed to produce both effects')
check(rr<=sr*.5,'Reduced is required to mask most Standard rain instances across tested sample')
check(rs<=ss*.5,'Reduced is required to mask most Standard steam instances across tested sample')
-- Call with shifted origin: authored local geometry must still translate with its anchor.
local delta=vec(11,5,-13)
local displaced={origin=frame.origin+delta,normal=frame.normal,street=frame.street}
local base=W.describe(frame,1.03,'standard')
local shifted=W.describe(displaced,1.03,'standard')
for _,k in ipairs({'rain','steam'}) do
 check(#base[k]==#shifted[k],k..' pool size changed when anchor translated')
 for i,b in ipairs(base[k]) do
  local q=shifted[k][i]
  if b.alpha>0 and q.alpha>0 then
   check((q.position-b.position-delta).Magnitude<1e-5,k..' is not following the anchor')
  end
 end
end
-- The production client uses the optional output argument; test pool reset and identity.
local out={rain={},steam={}}
check(W.describe(frame,5.1,'standard',out)==out,'Caller-owned reusable output replaced')
local rainSlot,steamSlot=out.rain[1],out.steam[1]
check(rainSlot and steamSlot,'No reusable row identities to audit')
W.describe(frame,7.2,'standard',out)
check(out.rain[1]==rainSlot and out.steam[1]==steamSlot,'Steady-mode row allocations replaced reused slots')
local returnSig=make(3.67,'standard')
W.describe(frame,3.67,'off',out)
inspect(out,'off')
W.describe(frame,3.67,'reduced',out)
local reducedSig=inspect(out,'reduced')
check(reducedSig==make(3.67,'reduced'),'Reused buffer leaked state into reduced restart')
W.describe(frame,3.67,'standard',out)
local returnedSig=inspect(out,'standard')
check(returnedSig==returnSig,'Reused buffer leaked state into standard restart')
print(('PASS Weather.describe | %d assertions; %d timestamps; pool rain=%d steam=%d; active sums standard=%d/%d reduced=%d/%d')
 :format(checks,#times,maxPool[1],maxPool[2],sr,ss,rr,rs))
