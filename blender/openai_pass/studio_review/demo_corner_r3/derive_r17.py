from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'RouteR16.server.luau').read_text(encoding='utf-8-sig')
def ins(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
def module(n):return (p/n).read_text(encoding='utf-8-sig')
rail=module('PlateRailR17.luau').replace('41.4+20*','77.0-40*').replace('120*t*(1-t)','-240*t*(1-t)').replace('49.6+k*.75','16.0+k*.75').replace('{.015,.565,.92}','{.015,.591,.96}')
alley=module('PlateAlleyR17.luau')
alley=alley.replace('ak("Right upper fiber-cement rooms project beyond old masonry",11.36,16.70,-65.8,-47.3,23.0,C(90,91,75),M.Concrete)','ab("Right upper cement rooms project beyond old masonry",14.03,20.15,-56.55,5.34,5.30,18.50,C(90,91,75),M.Concrete,true)')
alley=alley.replace('ak("Right receded rooftop plant set off the light slit",12.52,16.44,-62.1,-54.4,26.5,C(79,83,69),M.Concrete)','ab("Right receded plant set off the light slit",14.48,24.55,-58.25,3.92,3.50,7.7,C(79,83,69),M.Concrete,true)')
alley=alley.replace('>NA','') # stay independent of any source import
alley=alley.replace('for band,z in ipairs({-50.88,-62.38})','for band,z in ipairs({-49.18,-54.44,-62.38})').replace('local l,r=5.22,11.87','local l,r=(band==1 and 4.43 or 5.22),11.87').replace('(band==1 and 9.15 or 10.13)','(band==1 and 9.15 or 11.15)')
alley=alley.replace('-- Rail street side to the right when looking into plate B.','''-- The last inherited frontage footway stops at -34; this small inferred return connects its exact grade.
ab("Main street to service lane step-free throat",17.75,-.382,-36.35,7.52,.762,5.9,sidewalk,M.Concrete,true)
-- Rail street side to the left when facing into plate B.''')
ins('{22.8,24,31},{52,31,25},{86,33,34}', '{20.4,23.0,31},{37.2,9.50,25},{91,33,34}')
ins('local trZ=47.04\n'+s.split('local trZ=47.04\n',1)[1].split('-- Utility cable',1)[0],rail+'''-- East-facing true turn off the primary feed. Viaduct footing lives on an older raised bank north of this cut.
box(geo,"Rail junction asphalt turn through the loading block",77,-.648,65.1,53,1.05,14.20,C(71,72,61),M.Asphalt,true)
box(geo,"Old north lot carrying transverse rail base",67.2,-.37,50.5,28.7,.74,10.0,sidewalk,M.Concrete,true)
box(geo,"Lower sidewalk wraps the true east road opening",70.1,-.38,57.2,34.50,.76,3.04,sidewalk,M.Concrete,true)
box(geo,"Upper sidewalk follows returned curb beside raised pier lot",72.42,-.38,72.7,39.85,.76,2.38,sidewalk,M.Concrete,true)
for i=0,6 do
 if i~=3 then
  local z=59.15+i*1.95
  box(detail,"Flaked pavement stripes span true east turn",55.83,-.114,z,2.30,.010,.51+(i%3)*.08,C(114,109,94),M.Asphalt)
 end
end
'''+alley+'\n')
s=s.replace('PHOTO R16','PHOTO R17')
(p/'RouteR17.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r16.py').read_text(encoding='utf-8-sig').replace('R16','R17')
a="""assert '[PHOTO R17 PERF]' in review.text"""
c='''review.text=review.text.replace("local pins=", """axes[Enum.KeyCode.U]={V(48.7,68.2,-17.3),V(32.7,4.7,47.8),48}
axes[Enum.KeyCode.B]={V(8.38,5.05,-44.45),V(8.01,2.49,-69.88),55}
axes[Enum.KeyCode.M]={V(18.54,6.0,-33.5),V(8.29,3.9,-53.8),57}
axes[Enum.KeyCode.J]={V(23.4,6.3,61.6),V(61.1,11.0,63.7),58}
local pins=""")
rx="""local linked={
 V(22.61,-.05,65.0),V(17.78,0,65.0),V(17.78,0,26.0),V(17.78,0,4.0),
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
 print(("[PHOTO R17 LINKED AVATAR] %d/%d actual WalkSpeed 15 one setup: %s"):format(passed,2*(#linked-1),table.concat(results," / ")))
 busy=false
end
local function plate()
 local d=W.CurrentCamera
 local marks={{"rail_left",V(89.9,18.5,36.70)},{"rail_center",V(51.6,18.48,58.89)},{"rail_far",V(15.94,18.48,77.30)},{"near_zebra",V(37.5,-.105,17.3)},{"east_zebra",V(56,-.102,65.2)},{"alley_axis",V(8.27,0,-69.8)},{"alley_canopy",V(6.82,4.55,-69.05)},{"alley_warm",V(4.23,4.74,-55.49)},{"alley_left_line",V(11.93,0,-47.70)},{"alley_right_line",V(4.42,0,-47.70)}}
 for _,m in ipairs(marks) do
  local sp,on=d:WorldToViewportPoint(m[2])
  if sp.Z>0 then print(("[PHOTO R17 PLATE] %s u%.3f v%.3f depth%.2f on%s"):format(m[1],sp.X/d.ViewportSize.X,sp.Y/d.ViewportSize.Y,sp.Z,tostring(on))) end
 end
end
"""
review.text=review.text.replace("I.InputBegan:Connect",rx+"I.InputBegan:Connect")
review.text=review.text.replace("if processed then return end","if processed then return end\\n if key.KeyCode==Enum.KeyCode.P then task.spawn(linkedTrial);return end\\n if key.KeyCode==Enum.KeyCode.O then plate();return end")
'''+a
assert b.count(a)==1
b=b.replace(a,c)
(p/'build_place_r17.py').write_text(b,encoding='utf-8')

