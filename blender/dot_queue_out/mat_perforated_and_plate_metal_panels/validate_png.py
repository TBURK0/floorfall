import pathlib,struct,zlib
p=pathlib.Path('blender/dot_queue_out/mat_perforated_and_plate_metal_panels/stage_r2')
for f in sorted(p.glob('*.candidate.png')):
 b=f.read_bytes(); assert b[:8]==b'\x89PNG\r\n\x1a\n'
 k=8; chunks=[]; shape=None
 while k<len(b):
  n=struct.unpack_from('>I',b,k)[0];typ=b[k+4:k+8];data=b[k+8:k+8+n]
  assert zlib.crc32(typ+data)==struct.unpack_from('>I',b,k+8+n)[0]
  if typ==b'IHDR':shape=struct.unpack('>IIBBBBB',data)
  if typ==b'IDAT':chunks.append(data)
  k+=n+12
 w,h,depth,c,*tail=shape
 assert w==h==2048 and depth==8 and c in (0,2)
 stride=w*(3 if c==2 else 1)+1
 px=zlib.decompress(b''.join(chunks));assert len(px)==h*stride and all(px[i*stride]==0 for i in range(h))
 a=b''.join(px[i*stride+1:(i+1)*stride] for i in range(h));assert max(a)-min(a)>16
 if '_surface' in f.name:
  assert min(a[2::3])>=125 and sum(a[2::3])/w/h>192
  assert max(a[0::3])-min(a[0::3])>40 and max(a[1::3])-min(a[1::3])>40
 if '_cutout' in f.name:assert c==0 and .045<sum(q<51 for q in a)/len(a)<.69
 print(f.name, w,h,depth,('RGB' if c==2 else 'gray'),min(a),max(a))
