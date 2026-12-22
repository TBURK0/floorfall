import sys, xml.etree.ElementTree as E
from pathlib import Path
p=Path(sys.argv[1])
old=p/'Photo_Corner_Import_Review.rbxlx'
out=p/'Photo_Corner_Local_Play.rbxlx'
if out.exists(): raise FileExistsError(out)
d=E.parse(old); root=d.getroot()
rigs=[i for i in root.iter('Item') if i.get('class')=='Model' and i.findtext("Properties/string[@name='Name']")=='ImportedPhotoCorner']
assert len(rigs)==1
meshes=[i.find('Properties') for i in rigs[0].iter('Item') if i.get('class')=='MeshPart']
assert len(meshes)==14
def vec(e): return [float(e.findtext(n)) for n in 'XYZ']
def move(e,v):
    for n,x in zip('XYZ',v): e.find(n).text=format(x,'.10g')
def prop(i,n): return i.find(f"*[@name='{n}']")
def bounds():
    low=[1e10]*3; high=[-1e10]*3
    for m in meshes:
        a=prop(m,'CFrame'); h=vec(prop(m,'size')); v=vec(a)
        for i in range(3):
            r=sum(abs(float(a.findtext(f'R{i}{j}')))*h[j]/2 for j in range(3))
            low[i]=min(low[i],v[i]-r); high[i]=max(high[i],v[i]+r)
    return low,high
lo,hi=bounds()
ratio=33.55/(hi[1]-lo[1])
assert .015<ratio<.017 and abs(lo[1])<.01
palette={1:(103,58,45),2:(86,69,57),3:(95,83,62),4:(157,138,107),5:(40,40,37),6:(58,73,65),7:(41,42,38),8:(55,70,72),9:(89,96,88),10:(71,74,66),16:(58,60,52),17:(67,50,42)}
for m in meshes:
    for key in ('size','CFrame','PivotOffset'):
        el=prop(m,key)
        if el is not None: move(el,[z*ratio for z in vec(el)])
    n=int(prop(m,'Name').text.split()[0])
    if n in palette:
        r,g,b=palette[n]
        prop(m,'Color3uint8').text=str((255<<24)|(r<<16)|(g<<8)|b)
    prop(m,'Anchored').text='true'
    prop(m,'CanCollide').text=str(n in (1,2,10)).lower()
for item in root.iter('Item'):
    if item.get('class') not in ('Script','LocalScript'): continue
    prop_item=item.find('Properties')
    name=prop(prop_item,'Name').text
    if name not in ('Route','Review'): continue
    source=prop(prop_item,'Source')
    assert source is not None
    source.text=(source.text.replace('local V = Vector3.new','local V = function(x,y,z) return Vector3.new(-x,y,z) end')
      .replace('local V=Vector3.new','local V=function(x,y,z) return Vector3.new(-x,y,z) end')
      .replace('p.Size=hi-lo','p.Size=Vector3.new(math.abs(hi.X-lo.X),math.abs(hi.Y-lo.Y),math.abs(hi.Z-lo.Z))'))
lo,hi=bounds()
ext=[round(hi[i]-lo[i],5) for i in range(3)]
assert ext[0]<30 and ext[2]<30 and abs(lo[1])<.01, (lo,hi)
with out.open('xb') as f:d.write(f, encoding='utf-8')
assert sum(1 for e in E.parse(out).getroot().iter('Item') if e.get('class')=='MeshPart')==14
print('Local imported MeshParts=14; verified scaled XYZ size',ext,'origin bottom',lo[1], 'original import multiplier',1/ratio)
