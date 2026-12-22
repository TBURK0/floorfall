from pathlib import Path
import re
p=Path(__file__).resolve().parent
s=(p/'RouteR26.server.luau').read_text(encoding='utf-8-sig')
a=s.index('-- Restitch a thin isolated repair')
b=s.index('local wall=14.009',a)
s=s[:a]+'''-- Large vertical boardform liners on known solid piers from the authored opening datum.
-- A backing pass and tapered alternating joints, never small running-bond geometry.
for i,patch in ipairs({{-13.46,-12.62,1.3,4.9},{-1.90,-.16,1.15,4.9},{12.67,13.78,1.18,4.9},{-13.4,-12.4,7.85,11.75}}) do
 local a,b,lo,hi=table.unpack(patch)
 local c=({C(98,100,94),C(129,130,121),C(106,109,102),C(124,125,116)})[i]
 box(detail,"Cast panel faces on measured solid piers",14.054,(lo+hi)/2,(a+b)/2,.118,hi-lo,b-a,c,M.Concrete)
 box(detail,"Dark structural base strip below plaster joint",14.12,lo+.11,(a+b)/2,.044,.21,b-a-.045,C(71,74,70),M.Concrete)
 local step=(b-a)/3
 for j=1,2 do
  box(detail,"Continuous vertical formboard joint",14.115,(lo+hi)/2,a+j*step,.012,hi-lo-.21,.018,C(88,92,87),M.Concrete).CastShadow=false
 end
end
''' +s[b:]
s=s.replace('C(124,85,65);local brickB=C(79,69,56)','C(128,129,121);local brickB=C(83,86,80)')
s=s.replace('[17]={M.Brick,C(70,58,46)},[18]={M.Brick,C(65,60,48)}','[17]={M.Concrete,C(77,83,78)},[18]={M.Concrete,C(68,73,69)}')
s=s.replace('[3]={M.Sandstone,C(100,94,77)}','[3]={M.Concrete,C(105,108,100)}').replace('[4]={M.Limestone,C(126,119,102)}','[4]={M.Concrete,C(139,139,130)}')
s=s.replace('k==8 and M.Brick or (k%3==1 and M.Concrete or M.Brick)','k%3==1 and M.Concrete or M.Slate')
s=s.replace('M.Brick','M.Concrete')
# Neutralize colors in the old material family, retaining variation by luma. Excludes workshop warmth and separate roof/apron lighting.
old=(p/'RouteR26.server.luau').read_text(encoding='utf-8-sig')
for line in old.splitlines():
 if 'M.Brick' not in line or 'repointed' in line or 'M.Brick,brick' in line: continue
 pattern=r'C\((\d+),(\d+),(\d+)\)'
 for m in re.finditer(pattern,line):
  r,g,b=map(int,m.groups())
  if r-g>=5 and g-b>=5:
   v=round(.30*r+.59*g+.11*b)+3
   s=s.replace(m.group(0),f'C({v},{v+2},{v-3})')
s=s.replace('01 Old red pressed brick','01 Pale cast concrete shell').replace('brickA','castA').replace('brickB','castB')
s=s.replace('brick','concrete').replace('Brick','Concrete')
# Sparse precast eave and three real supporting members. Sit outside the front of the shell, above the protected ground route.
n='-- Offset door versus door-and-glass bay.'
assert s.count(n)==1
s=s.replace(n,'''-- Cantilever eyebrow tied to the original slab over the retained ground opening.
local top=.55+H1
vb("Cast canopy slab ties back into old lintel",14.32,top,(A+B)/2,1.75,.32,B-A+.32,C(121,122,113),M.Concrete)
for _,z in ipairs({A+.31,(A+B)/2,B-.28}) do
 local p=vb("Deep precast corbel under the overhang",14.25,top-.26,z,1.48,.31,.23,C(90,95,88),M.Concrete)
 p.CFrame*=CFrame.Angles(0,0,.15)
end
''' + n)
s=s.replace('PHOTO R26','PHOTO R27')
s+='''\nlocal nBrick,nMaps=0,0
for _,item in ipairs(W:GetDescendants()) do
 if item:IsA("BasePart") and item.Material.Name=="Brick" then nBrick+=1 end
 if item:IsA("Decal") or item:IsA("SurfaceAppearance") or (item:IsA("MeshPart") and item.TextureID~="") then nMaps+=1 end
end
assert(nBrick==0 and nMaps==0,"Visual scope contains unexpected baked maps or brick")
print(("[PHOTO R27 SURFACES] brick=%d authoredTextureMaps=%d builtin concrete/slate/metal fallbacks; no custom PBR"):format(nBrick,nMaps))
'''
(p/'RouteR27.server.luau').write_text(s,encoding='utf-8')
b=(p/'build_place_r26.py').read_text(encoding='utf-8-sig').replace('R26','R27')
k="with out.open('xb') as f:"
b=b.replace(k,'''roles={"01":"Pale cast concrete shell","02":"Dark formed base","17":"Damp runoff concrete","18":"Soot-dark precast"}
for node in q.iter('Item'):
 if node.get('class')=='MeshPart':
  label=tag(node,'Name')
  code=label.text.split()[0]
  if code in roles: label.text=code+' '+roles[code]
  m=node.find("Properties/Content[@name='TextureContent']")
  assert m is None or 'rbxasset' not in ''.join(m.itertext())
assert not any(node.get('class') in ('Decal','Texture','SurfaceAppearance','MaterialVariant') for node in q.iter('Item'))
'''+k)
b=b.replace('axes[Enum.KeyCode.Q]={','axes[Enum.KeyCode.I]={V(16.1,5.35,-13.9),V(14.04,5.90,-7.33),42}\naxes[Enum.KeyCode.Q]={')
(p/'build_place_r27.py').write_text(b,encoding='utf-8')
