from pathlib import Path
import sys,json,copy,struct
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from pypdf import PdfWriter
from PIL import Image
from tools import E846_io as io,E846_contract as p,E846_reference as q
from tools.E846_geometry_worker import geometry
from tools.E846_png_worker import png
out=sys.argv[1];cases=[]
for count in [36,37,38]:
 writer=PdfWriter()
 for _ in range(count):writer.add_blank_page(width=100,height=140)
 path=out+'/count_'+str(count)+'.pdf'
 with io.local(path).open('xb') as f:writer.write(f)
 try:value=geometry(io.local(path),[31,32],144)
 except ValueError:assert count!=37
 else:assert count==37 and value['pages'][0]['pixels']==[200,280]
 cases.append('pagecount-'+str(count))
for args in [(100,140,0,1),(100.25,140.75,90,1),(100,140,270,1),(True,140,0,1),(100,float('nan'),0,1),(100,140,45,1),(100,140,0,2),(5000,5000,0,1)]:
 values=[]
 for fn in [p.pixels,q.pixels]:
  try:values.append(fn(*args))
  except ValueError:values.append('REJECT')
 assert values[0]==values[1];cases.append('pixel-domain-'+str(len(cases)))
for pages,dpi,good in [([31,32],144,True),([31,32],True,False),([30,31],144,False),([32,31],144,False),([31,32],216,False),([True,32],144,False)]:
 try:p.schedule(pages,dpi)
 except ValueError:assert not good
 else:assert good
 cases.append('schedule-'+str(len(cases)))
for label,mode,size,expected,good in [('good','RGB',(20,30),[20,30],True),('wrongmode','RGBA',(20,30),[20,30],False),('wrongshape','RGB',(20,30),[30,20],False)]:
 path=out+'/'+label+'.png';Image.new(mode,size).save(io.local(path))
 try:png(path,expected)
 except ValueError:assert not good
 else:assert good
 cases.append('PNG-'+label)
path=out+'/bad.png';io.local(path).write_bytes(b'not PNG')
try:png(path,[20,30])
except ValueError:cases.append('PNG-bad-signature')
else:raise AssertionError('PNG')
try:p.aggregate([dict(pixels=[2000,3000])]*2)
except ValueError:cases.append('aggregateRGB-cap')
else:raise AssertionError('RGB')
io.write(out+'/fixture_checks.json',dict(status='PASS',cases=cases,case_count=len(cases),source_free=True));print('fixture checks '+str(len(cases)))
