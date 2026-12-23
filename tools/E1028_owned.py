import hashlib
from tools import E1028_io as io
from tools.E991_ledger_io import Writer
def example(i):
 p=[[[3,1],[0,1]],[[3,1],[3,1]],[[3,1],[6,1]]] if i%2==0 else [[[0,1],[3,1]],[[3,1],[3,1]],[[6,1],[3,1]]]
 plane=bytearray([1]*49)
 for x,y in ([(3,y) for y in range(7)] if i%2==0 else [(x,3) for x in range(7)]):plane[y*7+x]=0
 return p,bytes(plane)
def fixture(root,n=2,variant='positive'):
 io.local(root).mkdir(parents=True,exist_ok=False);inputs={}
 for role in ['A','B']:
  prefix=root+'/'+role;docs=Writer(io.local(prefix+'_documents.jsonl.gz'),8*2**20);pixels=Writer(io.local(prefix+'_pixels.jsonl.gz'),2**20);planes=[]
  for i in range(n):
   points,plane=example(i)
   if variant=='swapped':plane=example(1-i%2)[1]
   if variant=='tied':points,plane=example(0)
   if variant=='unsupported':points=[[[0,1],[0,1]]]*3
   path=prefix+'_'+str(i)+'_plane.bin';io.local(path).open('xb').write(plane);h=io.sha(path);planes.append(dict(path=path,bytes=49,SHA256=h));doc_hash=hashlib.sha256(io.canonical(points)).hexdigest();image_hash=hashlib.sha256(b'OWNED7x7'+plane).hexdigest()
   docs.add(dict(ordinal=i,source_SHA256=doc_hash,parse=dict(grammar=True,complete_accounting=True,summary=dict(rows=len(points)),lines=[dict(kind='ROW',values=p+[[0,1]]) for p in points])))
   pixels.add(dict(ordinal=i,source_SHA256=image_hash,condition=True,width=7,height=7,plane_bytes=49,plane_SHA256=h,zeros=plane.count(0),ones=plane.count(1)))
  inputs[role]=dict(planes=planes)
  for kind,w in [('documents',docs),('pixels',pixels)]:
   path=prefix+'_'+kind+'.jsonl.gz';receipt=prefix+'_'+kind+'_receipt.json';io.write(receipt,w.receipt());inputs[role][kind]=dict(path=path,receipt=receipt)
 return dict(inputs=inputs,pair_count=n,group_count=n//2,dimensions=[7,7])
