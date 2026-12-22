from pathlib import Path
import xml.etree.ElementTree as E
import hashlib
here=Path(__file__).resolve().parent
source=here.parents[1]/'photo_corner'/'studio'/'Photo_Corner_Local_Play.rbxlx'
out=here/'Floorfall_Photo_Corner_R15.rbxlx'
d=E.parse(source)
q=d.getroot()
n={it.findtext("Properties/string[@name='Name']"):it for it in q.iter('Item') if it.get('class') in ('Script','LocalScript')}
def tag(it,x):
 return it.find(f"Properties/*[@name='{x}']")
route=tag(n['Route'],'Source')
review=tag(n['Review'],'Source')
assert route is not None and review is not None
route.text=(here/'RouteR15.server.luau').read_text(encoding='utf-8-sig')
old=review.text
assert '      ' not in ('test',)
p='local pins='
assert old.count(p)==1
review.text=old.replace(p,"axes[Enum.KeyCode.H]={V(28,44,-27),V(4,16,12),44}\naxes[Enum.KeyCode.E]={V(18.7,4.85,-12.9),V(12.01,3.2,-7.18),49}\n"+p)
review.text=review.text.replace('local tests={}','''local tests={}
 local render=game:GetService("RunService").RenderStepped
 local times={}
 local connection=render:Connect(function(dt) times[#times+1]=dt*1000 end)''').replace('print("[PHOTO CORNER AVATAR] "','''connection:Disconnect()
 table.sort(times)
 if #times>0 then print(("[PHOTO R15 PERF] viewport=%dx%d samples=%d median=%.2fms p95=%.2fms"):format(W.CurrentCamera.ViewportSize.X,W.CurrentCamera.ViewportSize.Y,#times,times[math.ceil(#times*.50)],times[math.ceil(#times*.95)])) end
 print("[PHOTO CORNER AVATAR] "''')
review.text=review.text.replace('task.defer(setCam,Enum.KeyCode.X)', 'task.spawn(function() local char=P.Character or P.CharacterAdded:Wait();char:WaitForChild("Humanoid");task.wait(.5);setCam(Enum.KeyCode.X) end)')
review.text=review.text.replace("local pins=", "axes[Enum.KeyCode.G]={V(46,68,-48),V(0,27,30),49}\naxes[Enum.KeyCode.K]={V(23.4,9.2,12.9),V(13.18,18.2,24.54),49}\naxes[Enum.KeyCode.Y]={V(-36,69,-11),V(-33,28,29.5),48}\naxes[Enum.KeyCode.N]={V(22,5.65,10.2),V(15,8.15,20.5),49}\nlocal pins=")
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
    print("[PHOTO R15 PRACTICAL AB] cyan="..tostring(projector.Enabled))
   end
  end
 end''')
assert '[PHOTO R15 PERF]' in review.text
lighting=next(x for x in q.iter('Item') if x.get('class')=='Lighting')
tag(lighting,'LightingStyle').text='0'
tag(lighting,'Technology').text='4'
tag(lighting,'PrioritizeLightingQuality').text='true'
assert len([x for x in q.iter('Item') if x.get('class')=='MeshPart'])==14
with out.open('xb') as f: d.write(f,encoding='utf-8')
print(out,len(out.read_bytes()),'sha256',hashlib.sha256(out.read_bytes()).hexdigest())

