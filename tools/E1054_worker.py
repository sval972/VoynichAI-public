from pathlib import Path
import sys,itertools,gzip,hashlib,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1054_io as io
config,role=sys.argv[1:];c=io.read(config);assert role in ['A','B']and c['owned']in [True,False]
root=io.local(c['root']);assert root.is_relative_to(io.local(io.BASE))
if not c['owned']:
 io.verify();io.guard('OP_E1054_launch_gate_v1');assert c['spec']==io.read(io.SPEC)and c['modes']==dict(A='normal',B='normal')
mode=c['modes'][role];assert mode in ['normal','failed','missing','mutate']
if mode=='failed':raise RuntimeError('owned failure')
if mode=='missing':sys.exit(0)
from tools.E1054_laws_A import row as A
from tools.E1054_laws_B import row as B
fn=A if role=='A'else B;spec=c['spec'];out=root/(role+'_laws.jsonl.gz');h=hashlib.sha256();count=0
with out.open('xb')as f:
 with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0)as z:
  for n in spec['lengths']:
   for k in itertools.product(spec['numerators'],repeat=n):
    r=fn(list(k))
    if mode=='mutate'and count==0:r['independent']=not r['independent']
    b=io.encoded(r);h.update(b);z.write(b);count+=1
io.write(out.with_suffix('.receipt.json').relative_to(R).as_posix(),dict(utc=io.now(),role=role,records=count,decoded_SHA256=h.hexdigest(),compressed_SHA256=io.sha(out),pid=os.getpid(),parent_pid=os.getppid(),complete=True))
print('E1054 actor completed full constructed-law ledger.')
