from pathlib import Path
p=Path(__file__).parent
theme=(p/'KowloonThemeR12.luau').read_text(encoding='utf-8-sig')
s=(p/'RouteR11.server.luau').read_text(encoding='utf-8-sig')
# Keep the structurally connected corner and do not let the prior roadside traffic fixture become the landmark.
a='-- Clear signal silhouette'
b='-- A-mesh roof datum'
ix=s.index(a);jx=s.index(b)
assert ix<jx
s=s[:ix]+s[jx:]
old='for k,s in ipairs({{-31,24,26}'
assert s.count(old)==1
s=s.replace('facade(65,s[1],s[2],s[3],1,k)','facade(65,s[1],s[2],s[3]+(k>=2 and k<=5 and ((k%2)*9+7) or 0),1,k)')
# Replace the low west fronts under new occupied-envelope footprints instead of doubling window geometry.
v='else facade(5.4,s[1],s[2],s[3],-1,k+7) end'
assert s.count(v)==1
s=s.replace(v,'elseif s[1]>=131 then facade(5.4,s[1],s[2],s[3],-1,k+7) end')
theme=theme.replace('local deep=(floor+bay+mode)%4==0','local deep=(floor+bay+mode)%4==0\n    local lived=(floor+bay*2+mode)%9==2\n    local cold=(floor+bay*3+mode)%15==11')
v='f("Set-back opaque apartment door or glazing behind real reveals",zm,y+2.41,.13,bayWidth-.71,2.33,glassDead,M.SmoothPlastic,d)'
assert theme.count(v)==1
theme=theme.replace(v,'''f("Set-back dark glazed room beyond the reveal",zm,y+2.41,.13,bayWidth-.71,2.33,cold and C(52,57,46) or glassDead,M.SmoothPlastic,d)
     if lived then
      f("Real curtain panel left partially drawn",zm-bayWidth*.15,y+2.47,.076,bayWidth*.31,1.85,C(84,78,59),M.Fabric,d+.077)
      for i=1,4 do f("Pleat nested on old curtain",zm-bayWidth*.27+i*.11,y+2.48,.066,.035,1.84,C(76,73,52),M.Fabric,d+.119) end
     end''')
cue='print(string.format("[PHOTO R12 THEME]'
i=theme.index(cue)
theme=theme[:i]+'''
-- One thematic cyan group and a spatially separate warm home. The light emitters are physical, not fill cards.
local signX,signY,signZ=16.03,8.72,19.45
hp("Collapsed-service sign flange seated at concrete pier",14.27,signY+.1,signZ,.37,.63,.23,padIron,M.CorrodedMetal)
hp("Cantilevered blade sign bracket fixed into original concrete",15.36,signY+.99,signZ,2.36,.18,.18,padIron,M.CorrodedMetal)
lean("Compression brace connecting sign to mass",V(14.21,signY-.72,signZ),V(15.86,signY-.16,signZ),.129,padIron,M.CorrodedMetal)
local enamel=hp("Dim service cyan blade sign perpendicular to street",signX,signY,signZ,1.67,1.72,.192,C(36,53,51),M.Metal)
local teal=C(74,191,186)
for _,z in ipairs({signZ-.116,signZ+.116}) do
 for _,side in ipairs({-1,1}) do
  hp("Controlled cyan emissive blade edge",signX+side*.77,signY,z,.068,1.52,.067,teal,M.Neon)
 end
end
local optical=hp("Visible old cyan ballast slot on blade underside",signX,signY-.84,signZ,1.40,.09,.15,teal,M.Neon)
local pool=Instance.new("SurfaceLight",optical);pool.Name="Observed blade spill cyan";pool.Face=Enum.NormalId.Bottom
pool.Color=C(74,190,183);pool.Brightness=4.5;pool.Range=12;pool.Angle=91;pool.Shadows=true
for _,normal in ipairs({Enum.NormalId.Front,Enum.NormalId.Back}) do
 local gui=Instance.new("SurfaceGui",enamel);gui.Face=normal;gui.CanvasSize=Vector2.new(336,344);gui.AlwaysOnTop=false;gui.LightInfluence=.43
 local text=Instance.new("TextLabel",gui)
 text.Text="⟒ ϟ ┐\\n⟑ ⋮ ┤";text.Font=Enum.Font.GothamBold;text.TextSize=59;text.TextColor3=C(155,204,190)
 text.BackgroundTransparency=1;text.Size=UDim2.fromScale(1,.91)
end
local window=hp("Three warm frosted side-light panes in retained dark utility wing",14.17,12.26,20.87,.061,1.52,1.53,C(140,119,76),M.Glass)
window.Transparency=.14
hp("Old lower warm lamp rail anchors to bay",14.28,11.53,20.87,.17,.078,1.72,C(111,96,66),M.Metal)
for k=1,2 do hp("Warm utility pane slender mullion",14.26,12.25,20.87+(k-1.5)*.48,.102,1.54,.057,padIron,M.Metal) end
local internal=hp("Real pale utility lamp reflector inside glass bay",14.229,12.61,20.87,.125,.123,1.06,C(196,171,104),M.SmoothPlastic)
local warm=Instance.new("SurfaceLight",internal);warm.Name="Secondary pale warm utility interior";warm.Face=Enum.NormalId.Right
warm.Color=C(249,218,157);warm.Brightness=.73;warm.Range=4.8;warm.Angle=67;warm.Shadows=true
print("[PHOTO R12 PRACTICAL] originalWarmRegistry=1 additionalPaleWindow=1 cyanBladeGroup=1 neonHueCount=1")
'''+theme[i:]
marker='-- One rare pale fixture:'
assert s.count(marker)==1
s=s.replace(marker,theme+'\n'+marker)
s=s.replace('PHOTO R11','PHOTO R12')
s=s.replace('lights=1 noNeon=true','fixtures=3 neonHues=1')
s=s.replace('L.ClockTime=14.28;L.Brightness=1.28;L.GeographicLatitude=39','L.ClockTime=16.92;L.Brightness=1.16;L.GeographicLatitude=39')
s=s.replace('L.Ambient=C(96,94,86);L.OutdoorAmbient=C(119,120,109)','L.Ambient=C(79,81,74);L.OutdoorAmbient=C(93,98,90)')
s=s.replace('a.Color=C(190,195,182);a.Decay=C(146,159,137)','a.Color=C(168,183,163);a.Decay=C(131,150,127)')
(p/'RouteR12.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r11.py').read_text(encoding='utf-8-sig').replace('R11','R12')
(p/'build_place_r12.py').write_text(b,encoding='utf-8')

