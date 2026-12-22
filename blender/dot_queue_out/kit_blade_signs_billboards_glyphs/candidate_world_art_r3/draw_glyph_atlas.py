"""Build an original neutral 2048 px RGBA stencil atlas with no dependencies."""
import math,struct,zlib,json,hashlib
N=2048; C=512
SHAPES=[
[(0,3),(3,3),(2,2),(2,0)],[(0,1),(1,2),(3,2),(3,0)],[(0,0),(0,2),(2,2),(3,3)],[(0,3),(1,1),(3,1),(3,3)],[(0,1),(3,1),(2,2),(0,3)],
[(0,2),(2,3),(3,3),(1,1),(3,0)],[(0,0),(1,1),(1,3),(3,2)],[(0,1),(0,3),(3,3),(2,2),(3,0)],[(0,3),(2,1),(3,2),(3,0)],[(0,2),(2,2),(1,3),(1,0)],[(0,0),(2,0),(1,2),(3,3)],[(0,3),(0,1),(2,0),(3,2)],[(0,1),(3,3),(3,1),(2,0)],[(0,3),(2,3),(3,2),(1,1),(2,0)],[(0,0),(2,2),(0,3),(3,3)],[(0,2),(1,3),(3,3),(2,0)]]
def chunk(n,d):return struct.pack('>I',len(d))+n+d+struct.pack('>I',zlib.crc32(n+d))
def generate(d):
 pix=bytearray([232,228,208,0])*(N*N);layout=[]
 for i,path in enumerate(SHAPES):
  col,row=i%4,i//4;x0,y0=C*col,C*row
  alt=[(0,0),(1,0),(2,1)] if i%2 else [(0,2),(1,1),(1,0)]
  for route in (path,alt):
   for A,B in zip(route,route[1:]):
    ax,ay=x0+90+110*A[0],y0+420-110*A[1];bx,by=x0+90+110*B[0],y0+420-110*B[1]
    dx,dy=bx-ax,by-ay; q=dx*dx+dy*dy;r=16 if route is path else 12
    for yp in range(min(ay,by)-r-1,max(ay,by)+r+2):
     for xp in range(min(ax,bx)-r-1,max(ax,bx)+r+2):
      t=max(0,min(1,((xp+.5-ax)*dx+(yp+.5-ay)*dy)/q))
      v=int(255*max(0,min(1,r+.5-math.hypot(xp+.5-ax-t*dx,yp+.5-ay-t*dy))))
      k=4*(N*yp+xp)+3
      if v>pix[k]:pix[k]=v
  pad=28
  layout.append({'id':f'FLOOR_G{i:02d}','pixel_cell_top_left':[x0,y0,C,C],'uv_bounds_blender':[round((x0+pad)/N,7), round(1-(y0+C-pad)/N,7), round((x0+C-pad)/N,7),round(1-(y0+pad)/N,7)]})
 raw=bytearray()
 for j in range(N):raw.extend(b'\0');raw.extend(pix[j*N*4:(j+1)*N*4])
 out=d/'invented_glyph_atlas_rgba.png';out.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',N,N,8,6,0,0,0))+chunk(b'sRGB',b'\0')+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b''))
 info={'file':'textures/'+out.name,'width':N,'height':N,'rgba':True,'alpha':'straight linear coverage','origin':'lower left UV, upper left pixels','layout':layout,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
 (d.parent/'glyph_atlas_layout.json').write_text(json.dumps(info,indent=2))
 return {k:v for k,v in info.items() if k!='layout'}|{'layout_manifest':'glyph_atlas_layout.json'}

