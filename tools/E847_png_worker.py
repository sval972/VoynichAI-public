from pathlib import Path
import sys,struct,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E847_io as io
def png(path,expected):
 from PIL import Image
 raw=io.local(path).read_bytes()
 if len(raw)<33 or raw[:8]!=b'\x89PNG\r\n\x1a\n' or raw[12:16]!=b'IHDR':raise ValueError('PNG envelope')
 w,h=struct.unpack('>II',raw[16:24]);bits,color=raw[24:26]
 if [w,h]!=expected or w*h>6000000 or bits!=8 or color!=2:raise ValueError('PNG geometry/mode')
 with Image.open(io.local(path)) as image:
  if image.format!='PNG' or image.mode!='RGB' or list(image.size)!=expected:raise ValueError('image geometry')
  image.load();assert len(image.tobytes())==w*h*3
 return dict(path=path,sha256=io.sha(path),bytes=len(raw),pixels=[w,h],mode='RGB',bits=8,full_frame=True)
if __name__=='__main__':
 geometry_path,folder,out=sys.argv[1:];g=io.read(geometry_path);assert g['ready'];rows=[]
 for p in g['producer']['pages']:
  path=folder+f"/page-{p['PDF_page']:02}.png";rows.append(dict(PDF_page=p['PDF_page'],**png(path,p['pixels'])))
 assert sorted(x.name for x in io.local(folder).iterdir())==[f'page-{i:02}.png' for i in range(9,15)]
 io.write(out,dict(utc=io.now(),ready=True,pages=rows,compressed_bytes=sum(x['bytes'] for x in rows)));print('PNG checks complete')
