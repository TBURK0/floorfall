import json, re, subprocess, sys, math, csv, io
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
root=Path(__file__).resolve().parent
prov=json.loads((root/'V4_Placement_Provenance.json').read_text())
src=(root/'src/server/Clutter.luau').read_text()
n=np.array(prov['placements']['Cool']['normal']); o=np.array(prov['placements']['Cool']['origin']); up=np.array([0.,1.,0.]); tan=np.cross(up,n)
match=re.search(r'"Shallow duct chassis",([^\n]+)\)',src);assert match
su,sy,sd,sw,sh,st=map(float,match.group(1).split(',')[:6])
vent=o+su*tan+sy*up+(sd+st*.55)*n
raw=subprocess.check_output(['texlua',str(root/'sample_weather.lua'),str(root/'src/shared/Weather.luau'),str(vent[0]),str(vent[1]),str(vent[2]),str(n[0]),str(n[2])],text=True)
(root/'V5_exact_samples.csv').write_text('mode,time,layer,index,x,y,z,opacity,length_or_width,height\n'+raw)
frames={}
for m,t,k,i,x,y,z,a,w,h in csv.reader(io.StringIO(raw)):
 d=frames.setdefault((m,float(t)),[])
 d.append((k,np.array([float(x),float(y),float(z)]),float(a),float(w),float(h)))
W,H=960,395
def render(mode,t):
 pos,M=map(np.array,prov['cameras']['Street']);scale=H/2/math.tan(math.radians(32))
 base=Image.open(root/'V4_offline_Street.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
 baseline=Image.open(root/'V3_native_Street.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
 effect=Image.new('RGBA',(W,H)); draw=ImageDraw.Draw(effect)
 def project(p):
  x,y,z=(p-pos)@M
  if z>=-0.1:return None
  return (W/2+scale*x/-z,H/2-scale*y/-z,scale/-z)
 indic=0
 for k,p,a,w,h in frames[(mode,t)]:
  if k=='indicator':indic=a;continue
  q=project(p)
  if not q:continue
  x,y,s=q
  if k=='steam':
   for r in (1.4,1.13,.95,.71):
    draw.ellipse((x-w*s*r/2,y-h*s*r/2,x+w*s*r/2,y+h*s*r/2),fill=(191,194,183,round(a*210/r)))
  else:
   q2=project(p+w*(up+.11*n+.083*tan));draw.line((x,y,q2[0],q2[1]),fill=(178,187,173,round(a*255)),width=1)
 stage=Image.alpha_composite(base.convert('RGBA'),effect).convert('RGB')
 return baseline,stage,indic
font=ImageFont.load_default(size=16)
for label,mode,t in [('Off','off',0),('A','standard',1.27),('B','standard',4.21),('C','standard',8.21),('Reduced','reduced',4.21)]:
 b,p,i=render(mode,t)
 out=Image.new('RGB',(W,460),(25,30,35));d=ImageDraw.Draw(out)
 d.text((10,7),f'V5 OFFLINE / {mode}; t={t:.2f}s / EXACT SOURCE POSITIONS',font=font,fill='white')
 d.text((10,29),'Only V4 box geometry and V5 motion; scene occlusion, lighting and Roblox rendering not simulated.',font=font,fill=(183,199,201))
 out.paste(p,(0,54))
 d.text((680,426),f'Meter readout blend: {i:.3f}',font=font,fill=(198,194,156))
 out.save(root/f'V5_Offline_{label}.png')
print('samples',len(raw.splitlines()),'anchor',tuple(vent))

