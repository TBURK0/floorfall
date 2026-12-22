local path,px,py,pz,nx,nz=arg[1],tonumber(arg[2]),tonumber(arg[3]),tonumber(arg[4]),tonumber(arg[5]),tonumber(arg[6])
local V={}
function V.__add(a,b) return setmetatable({X=a.X+b.X,Y=a.Y+b.Y,Z=a.Z+b.Z},V) end
function V.__mul(a,b) return setmetatable({X=a.X*b,Y=a.Y*b,Z=a.Z*b},V) end
Vector3={new=function(x,y,z) return setmetatable({X=x,Y=y,Z=z},V) end}
local W=assert(loadfile(path))()
local a={origin=Vector3.new(px,py,pz),normal=Vector3.new(nx,0,nz),street=Vector3.new(nz,0,-nx),floorOffset=1.75}
for _,m in ipairs({'off','reduced','standard'})do
 for _,t in ipairs({0,.37,1.27,2.61,4.21,6.93,8.21,9.78,10})do
  local o=W.describe(a,t,m)
  print(string.format('%s,%g,indicator,0,0,0,0,%.7f,0,0',m,t,o.indicator))
  for _,group in ipairs({'rain','steam'})do
   for i,p in ipairs(o[group])do
    print(string.format('%s,%g,%s,%d,%.6f,%.6f,%.6f,%.7f,%.6f,%.6f',m,t,group,i,p.position.X,p.position.Y,p.position.Z,p.alpha,p.length or p.width,p.height or 0))
   end
  end
 end
end

