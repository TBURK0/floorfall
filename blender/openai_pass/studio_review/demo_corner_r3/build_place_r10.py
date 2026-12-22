from pathlib import Path
import xml.etree.ElementTree as E
import hashlib
here=Path(__file__).resolve().parent
source=here.parents[1]/'photo_corner'/'studio'/'Photo_Corner_Local_Play.rbxlx'
out=here/'Floorfall_Photo_Corner_R10.rbxlx'
d=E.parse(source)
q=d.getroot()
n={it.findtext("Properties/string[@name='Name']"):it for it in q.iter('Item') if it.get('class') in ('Script','LocalScript')}
def tag(it,x):
 return it.find(f"Properties/*[@name='{x}']")
route=tag(n['Route'],'Source')
review=tag(n['Review'],'Source')
assert route is not None and review is not None
route.text=(here/'RouteR10.server.luau').read_text(encoding='utf-8-sig')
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
 if #times>0 then print(("[PHOTO R10 PERF] viewport=%dx%d samples=%d median=%.2fms p95=%.2fms"):format(W.CurrentCamera.ViewportSize.X,W.CurrentCamera.ViewportSize.Y,#times,times[math.ceil(#times*.50)],times[math.ceil(#times*.95)])) end
 print("[PHOTO CORNER AVATAR] "''')
review.text=review.text.replace('task.defer(setCam,Enum.KeyCode.X)', 'task.spawn(function() local char=P.Character or P.CharacterAdded:Wait();char:WaitForChild("Humanoid");task.wait(.5);setCam(Enum.KeyCode.X) end)')
assert '[PHOTO R10 PERF]' in review.text
lighting=next(x for x in q.iter('Item') if x.get('class')=='Lighting')
tag(lighting,'LightingStyle').text='0'
tag(lighting,'Technology').text='4'
tag(lighting,'PrioritizeLightingQuality').text='true'
assert len([x for x in q.iter('Item') if x.get('class')=='MeshPart'])==14
with out.open('xb') as f: d.write(f,encoding='utf-8')
print(out,len(out.read_bytes()),'sha256',hashlib.sha256(out.read_bytes()).hexdigest())

