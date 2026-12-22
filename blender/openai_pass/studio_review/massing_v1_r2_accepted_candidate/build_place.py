from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree
import sys
p=Path(sys.argv[1]);out=p/'Floorfall_Massing_V1_Final_Candidate.rbxlx';assert not out.exists()
x=Element('roblox',version='4');idx=0
def it(par,c,n):
 global idx
 idx+=1
 node=SubElement(par,'Item',{'class':c,'referent':'REF%d'%idx});q=SubElement(node,'Properties');SubElement(q,'string',name='Name').text=n
 return node,q
def add(folder,par):
 for file in sorted(folder.glob('*.luau')):
  parts=file.name[:-5].split('.');kind=parts[-1] if len(parts)>1 else None
  cl={'server':'Script','client':'LocalScript'}.get(kind,'ModuleScript');n=parts[0]
  node,q=it(par,cl,n);SubElement(q,'string',name='Source').text=file.read_text('utf-8')
w,_=it(x,'Workspace','Workspace');p0,b=it(w,'Part','Baseplate');SubElement(b,'bool',name='Anchored').text='true'
sz=SubElement(b,'Vector3',name='size');cf=SubElement(b,'CoordinateFrame',name='CFrame')
for n,v,f in zip('XYZ',(720,4,720),(0,-2,0)):
 SubElement(sz,n).text=str(v);SubElement(cf,n).text=str(f)
for a in range(3):
 for z in range(3): SubElement(cf,f'R{a}{z}').text='1' if a==z else '0'
l,b=it(x,'Lighting','Lighting');SubElement(b,'token',name='Technology').text='4'
r,_=it(x,'ReplicatedStorage','ReplicatedStorage');d,_=it(r,'Folder','Shared');add(p/'src/shared',d)
s,_=it(x,'ServerScriptService','ServerScriptService');d,_=it(s,'Folder','Review');add(p/'src/server',d)
st,_=it(x,'StarterPlayer','StarterPlayer');d,_=it(st,'StarterPlayerScripts','StarterPlayerScripts');add(p/'src/client',d)
with out.open('xb') as f: ElementTree(x).write(f,encoding='utf-8')
print(out,out.stat().st_size)