from math import gcd
from tools import E1013_io as io
from tools.E1000_frame_B import decode
def load(d):
 a=d['trajectories'];file=io.local(a['path'])
 if file.stat().st_size!=a['bytes'] or a['bytes']>4194304 or io.sha(a['path'])!=a['SHA256']:raise ValueError('trajectory identity')
 body=file.read_bytes();parts=body.splitlines(keepends=True);trajectories=[]
 if len(parts)!=8:raise ValueError('eight trajectory rows')
 for ordinal,line in enumerate(parts):
  record=decode(line)
  if io.canonical(record)!=line or record['ordinal']!=ordinal or record['parse']['grammar'] is not True:raise ValueError('trajectory frame')
  pts=[]
  for item in record['parse']['lines']:
   if item['kind']!='ROW':continue
   values=item['values']
   if type(values)!=list or len(values)!=3:raise ValueError('three values')
   for pair in values:
    if type(pair)!=list or len(pair)!=2 or type(pair[0])!=int or type(pair[1])!=int or pair[1]<1 or gcd(pair[0],pair[1])!=1:raise ValueError('rational')
   pts.append([values[0],values[1]])
  if len(pts)<1 or len(pts)>4096 or len(pts)!=record['parse']['summary']['rows']:raise ValueError('point count')
  trajectories.append(pts)
 e=d['pixel_ledger'];p=io.local(e['path'])
 if p.stat().st_size!=e['bytes'] or e['bytes']>1048576 or io.sha(e['path'])!=e['SHA256']:raise ValueError('sample ledger identity')
 lines=p.read_bytes().splitlines(keepends=True)
 if len(lines)!=8 or len(d['samples'])!=8:raise ValueError('eight samples')
 images=[]
 for i in range(8):
  row=decode(lines[i]);source=d['samples'][i];w=source['width'];h=source['height']
  if io.canonical(row)!=lines[i] or row['ordinal']!=source['ordinal'] or source['ordinal']!=i or row['condition'] is not True or row['width']!=w or row['height']!=h or row['plane_bytes']!=source['bytes'] or source['bytes']!=w*h or w*h>16384 or row['plane_SHA256']!=source['SHA256']:raise ValueError('sample frame')
  f=io.local(source['path'])
  if f.stat().st_size!=source['bytes'] or io.sha(source['path'])!=source['SHA256']:raise ValueError('sample file identity')
  plane=f.read_bytes();zero=one=0
  for bit in plane:
   if bit==0:zero+=1
   elif bit==1:one+=1
   else:raise ValueError('sample value')
  if zero!=row['zeros'] or one!=row['ones']:raise ValueError('sample counts')
  images.append((w,h,plane))
 return trajectories,images
