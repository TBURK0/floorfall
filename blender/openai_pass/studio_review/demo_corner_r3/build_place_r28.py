from pathlib import Path
import xml.etree.ElementTree as E
import hashlib
here=Path(__file__).resolve().parent
source=here.parents[1]/'photo_corner'/'studio'/'Photo_Corner_Local_Play.rbxlx'
out=here/'Floorfall_Photo_Corner_R28.rbxlx'
d=E.parse(source)
q=d.getroot()
n={it.findtext("Properties/string[@name='Name']"):it for it in q.iter('Item') if it.get('class') in ('Script','LocalScript')}
def tag(it,x):
 return it.find(f"Properties/*[@name='{x}']")
route=tag(n['Route'],'Source')
review=tag(n['Review'],'Source')
assert route is not None and review is not None
route.text=(here/'RouteR28.server.luau').read_text(encoding='utf-8-sig')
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
 if #times>0 then print(("[PHOTO R28 PERF] viewport=%dx%d samples=%d median=%.2fms p95=%.2fms"):format(W.CurrentCamera.ViewportSize.X,W.CurrentCamera.ViewportSize.Y,#times,times[math.ceil(#times*.50)],times[math.ceil(#times*.95)])) end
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
    print("[PHOTO R28 PRACTICAL AB] cyan="..tostring(projector.Enabled))
   end
  end
 end''')
review.text=review.text.replace("local pins=", """axes[Enum.KeyCode.U]={V(39.744,55.183,119.23),V(25.404,8.885,75.919),49.50}
axes[Enum.KeyCode.B]={V(8.19,4.32,-44.45),V(8.42,5.14,-69.88),57}
axes[Enum.KeyCode.M]={V(18.54,6.0,-33.5),V(8.29,3.9,-53.8),57}
axes[Enum.KeyCode.J]={V(23.4,6.3,61.6),V(61.1,11.0,63.7),58}
axes[Enum.KeyCode.I]={V(16.1,5.35,-13.9),V(14.04,5.90,-7.33),42}
axes[Enum.KeyCode.Q]={V(26,5.3,22),V(15,7.1,-2),math.deg(2*math.atan(math.tan(math.rad(34))*9/16))}
local pins=""")
rx="""local linked={
 V(91.0,-.05,66.3),V(70.0,-.05,66.3),V(47.0,-.05,66.0),V(22.61,-.05,65.0),V(17.78,0,65.0),V(17.78,0,26.0),V(17.78,0,4.0),
 V(17.78,0,-21.6),V(17.78,0,-43.4),V(12.02,-.04,-43.4),V(8.22,-.04,-43.4),
 V(8.26,-.04,-52.2),V(8.23,-.04,-60.0),V(8.13,-.04,-67.2),V(5.75,-.04,-68.5),
 V(1.60,-.04,-68.5)
}
local function linkedTrial()
 if busy then return end
 busy=true
 local char=P.Character or P.CharacterAdded:Wait()
 local h=char:WaitForChild("Humanoid")
 char:PivotTo(CFrame.new(linked[1]+V(0,3.05,0)))
 h.WalkSpeed=15
 local results,passed={},0
 local function step(k)
  h:MoveTo(linked[k])
  local ok=h.MoveToFinished:Wait()
  local d=(char:GetPivot().Position-linked[k])*Vector3.new(1,0,1)
  local valid=ok and d.Magnitude<=1.65
  results[#results+1]=("%d:%s(%.2f)"):format(k,valid and "PASS" or "FAIL",d.Magnitude)
  if valid then passed+=1 end
  return valid
 end
 for k=2,#linked do if not step(k) then break end end
 if passed==#linked-1 then
  for k=#linked-1,1,-1 do if not step(k) then break end end
 end
 print(("[PHOTO R28 LINKED AVATAR] %d/%d actual WalkSpeed 15 one setup: %s"):format(passed,2*(#linked-1),table.concat(results," / ")))
 busy=false
end
local function plate()
 local d=W.CurrentCamera
 local marks={{"rail_left",V(75.0,18.5,61.5)},{"rail_center",V(51.6,18.48,52.16)},{"rail_far",V(15.94,18.48,40.80)},{"near_zebra",V(37.5,-.105,92)},{"east_zebra",V(51,-.102,61)},{"alley_axis",V(8.27,0,-69.8)},{"alley_canopy",V(9.94,4.55,-69.05)},{"alley_warm",V(5.17,4.74,-55.49)},{"alley_left_line",V(11.93,0,-47.70)},{"alley_right_line",V(4.42,0,-47.70)}}
 for _,v in ipairs({.44,.47,.50}) do
   local ray=d:ViewportPointToRay(d.ViewportSize.X*.465,d.ViewportSize.Y*v)
   local hit=W:Raycast(ray.Origin,ray.Direction*300)
   if hit then print(("[PHOTO R28 BAND] v%.2f %s %s"):format(v,hit.Instance:GetFullName(),tostring(hit.Position))) end
 end
 for _,m in ipairs(marks) do
  local sp,on=d:WorldToViewportPoint(m[2])
  if sp.Z>0 then print(("[PHOTO R28 PLATE] %s u%.3f v%.3f depth%.2f on%s"):format(m[1],sp.X/d.ViewportSize.X,sp.Y/d.ViewportSize.Y,sp.Z,tostring(on))) end
 end
end
"""
review.text=review.text.replace("I.InputBegan:Connect",rx+"I.InputBegan:Connect")
review.text=review.text.replace("if processed then return end","if processed then return end\n if key.KeyCode==Enum.KeyCode.P then task.spawn(linkedTrial);return end\n if key.KeyCode==Enum.KeyCode.U or key.KeyCode==Enum.KeyCode.B then setCam(key.KeyCode);task.delay(.30,plate);return end")
assert '[PHOTO R28 PERF]' in review.text
lighting=next(x for x in q.iter('Item') if x.get('class')=='Lighting')
tag(lighting,'LightingStyle').text='0'
tag(lighting,'Technology').text='4'
tag(lighting,'PrioritizeLightingQuality').text='true'
assert len([x for x in q.iter('Item') if x.get('class')=='MeshPart'])==14
roles={"01":"Pale cast concrete shell","02":"Dark formed base","17":"Damp runoff concrete","18":"Soot-dark precast"}
for node in q.iter('Item'):
 if node.get('class')=='MeshPart':
  label=tag(node,'Name')
  code=label.text.split()[0]
  if code in roles: label.text=code+' '+roles[code]
  m=node.find("Properties/Content[@name='TextureContent']")
  assert m is None or 'rbxasset' not in ''.join(m.itertext())
assert not any(node.get('class') in ('Decal','Texture','SurfaceAppearance','MaterialVariant') for node in q.iter('Item'))
with out.open('xb') as f: d.write(f,encoding='utf-8')
print(out,len(out.read_bytes()),'sha256',hashlib.sha256(out.read_bytes()).hexdigest())

