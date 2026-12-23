from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from pypdf import PdfWriter
from PIL import Image
from tools import E847_io as io,E847_contract as p,E847_reference as q
from tools.E847_geometry_worker import geometry
from tools.E847_png_worker import png
out=sys.argv[1];cases=[];pages=list(range(9,15))
for count in [20,21,22]:
 writer=PdfWriter()
 for _ in range(count):writer.add_blank_page(width=100,height=140)
 path=out+'/count_'+str(count)+'.pdf'
 with io.local(path).open('xb') as f:writer.write(f)
 try:v=geometry(io.local(path),pages,144)
 except ValueError:assert count!=21
 else:assert count==21 and v['page_count']==21 and len(v['pages'])==6 and v['pages'][0]['pixels']==[200,280]
 cases.append('pagecount-'+str(count))
for args in [(100,140,0,1),(100.25,140.75,90,1),(100,140,270,1),(True,140,0,1),(100,float('nan'),0,1),(100,140,45,1),(100,140,0,2),(5000,5000,0,1)]:
 got=[]
 for fn in [p.pixels,q.pixels]:
  try:got.append(fn(*args))
  except ValueError:got.append('REJECT')
 assert got[0]==got[1];cases.append('pixel-domain-'+str(len(cases)))
for pp,dpi,good in [(pages,144,True),(pages,True,False),(list(range(8,14)),144,False),(pages[::-1],144,False),(pages,216,False),([True]+pages[1:],144,False)]:
 try:p.schedule(pp,dpi)
 except ValueError:assert not good
 else:assert good
 cases.append('schedule-'+str(len(cases)))
for label,mode,expected,good in [('good','RGB',[20,30],True),('wrongmode','RGBA',[20,30],False),('wrongshape','RGB',[30,20],False)]:
 path=out+'/'+label+'.png';Image.new(mode,(20,30)).save(io.local(path))
 try:png(path,expected)
 except ValueError:assert not good
 else:assert good
 cases.append('PNG-'+label)
path=out+'/bad.png';io.local(path).write_bytes(b'notPNG')
try:png(path,[20,30])
except ValueError:cases.append('PNG-bad-envelope')
else:raise AssertionError('PNG')
try:p.aggregate([dict(pixels=[2000,3000])]*4)
except ValueError:cases.append('aggregateRGB-cap')
else:raise AssertionError('RGB')
io.write(out+'/fixture_checks.json',dict(status='PASS',cases=cases,case_count=len(cases),source_free=True));print('fixture checks complete')
