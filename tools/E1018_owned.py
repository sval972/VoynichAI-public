import hashlib,copy
from tools import E1018_io as io
from tools.E991_ledger_io import Writer
def fixture(root,n=4,variant='mixed'):
 io.local(root).mkdir(parents=True,exist_ok=False);inputs={}
 for role in ['A','B']:
  prefix=root+'/'+role;docs=Writer(io.local(prefix+'_documents.jsonl.gz'),8*2**20);pixels=Writer(io.local(prefix+'_pixels.jsonl.gz'),2**20);planes=[]
  for i in range(n):
   points=[[[0,1],[0,1],[0,1]],[[1,1],[1,1],[3,1]]]
   if variant=='mixed' and i%4==0:points[1][0]=[0,1]
   if variant=='mixed' and i%4==1:points[1][1]=[0,1]
   if variant=='mixed' and i%4==2:points[1][0]=points[1][1]=[0,1]
   plane=bytes([0,1,1,1,0,1,1,1,1]);path=prefix+'_'+str(i)+'_plane.bin';io.local(path).open('xb').write(plane);h=io.sha(path);planes.append(dict(path=path,bytes=9,SHA256=h));doc_hash=hashlib.sha256(io.canonical(points)).hexdigest();image_hash=hashlib.sha256(b'owned image'+str(i).encode()).hexdigest()
   docs.add(dict(ordinal=i,source_SHA256=doc_hash,parse=dict(grammar=True,complete_accounting=True,summary=dict(rows=len(points)),lines=[dict(kind='ROW',values=p) for p in points])))
   pixels.add(dict(ordinal=i,source_SHA256=image_hash,condition=True,width=3,height=3,plane_bytes=9,plane_SHA256=h,zeros=plane.count(0),ones=plane.count(1)))
  inputs[role]=dict(planes=planes)
  for kind,writer in [('documents',docs),('pixels',pixels)]:
   path=prefix+'_'+kind+'.jsonl.gz';receipt=prefix+'_'+kind+'_receipt.json';io.write(receipt,writer.receipt());inputs[role][kind]=dict(path=path,receipt=receipt)
 return dict(inputs=inputs,pair_count=n,dimensions=[3,3])
