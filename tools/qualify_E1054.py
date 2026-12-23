from pathlib import Path
import sys,itertools,copy,gzip,json
from fractions import Fraction as F
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1054_io as io
from tools.E1054_laws_A import row as A
from tools.E1054_laws_B import row as B
from tools.E1054_driver import run,audit
base=io.BASE+'/qualification/v1';io.local(base).mkdir(parents=True,exist_ok=False);cases=0
for n in [2,3,4]:
 for k in itertools.product([0,2,4],repeat=n):
  a=A(list(k));assert a==B(list(k));q=[F(*x)for x in a['joint']];assert sum(q)==1 and all(x>=0 for x in q)and F(*a['TV'])==2*abs(F(*a['delta']));cases+=1
for k,d,tv,joint in [([2,2,2],[0,1],[0,1],[[1,4]]*4),([0,4,0],[ -1,4],[1,2],[[0,1],[1,2],[1,2],[0,1]]),([1,3,1,3,1],[-1,16],[1,8],[[3,16],[5,16],[5,16],[3,16]]),([1,1,3,3],[1,36],[1,18],[[13,48],[5,16],[7,48],[13,48]]),([1,3],[0,1],[0,1],[[3,16],[9,16],[1,16],[3,16]])]:
 for fn in [A,B]:
  r=fn(k);assert r['delta']==d and r['TV']==tv and r['joint']==joint
 cases+=1
for bad in [None,[],[1],[1]*7,[True,1],[1.0,1],[-1,1],[5,1],(1,2),['1',2]]:
 for fn in [A,B]:
  try:fn(bad)
  except (ValueError,TypeError):cases+=1
  else:raise AssertionError('bad law accepted')
spec=io.read(io.SPEC);small=copy.deepcopy(spec);small.update(lengths=[2,3],numerators=[0,2,4],expected_profiles=36)
for name,modes,timeout,success in [('normal',dict(A='normal',B='normal'),60,True)]+[(role+'_'+mode,{x:mode if x==role else 'normal'for x in ['A','B']},60,False)for role in ['A','B']for mode in ['failed','missing','mutate']]+[('deadline',dict(A='normal',B='normal'),0.001,False)]:
 s=copy.deepcopy(small);s['actor_timeout_seconds']=timeout;config=base+'/'+name+'_config.json';io.write(config,dict(owned=True,root=base+'/'+name,spec=s,modes=modes));out=run(config);assert(out['P0']=='PASS_SCOPED_PROVENANCE')==success and out['all_owned_children_ended'];cases+=1
 if success:assert out['secondary_prediction_pass']and out['projection']['counts']['profiles']==36
# Both actors consistently forged: preserve originals, verify parent algebra rejects.
root=io.local(base+'/both_forged');root.mkdir()
orig=io.local(base+'/normal/A_laws.jsonl.gz')
with gzip.open(orig,'rb')as z:rows=[json.loads(b)for b in z]
rows[0]['TV']=[1,1]
import hashlib
for role in ['A','B']:
 p=root/(role+'_laws.jsonl.gz');h=hashlib.sha256()
 with p.open('xb')as f:
  with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0)as z:
   for r in rows:b=io.encoded(r);h.update(b);z.write(b)
 io.write(p.with_suffix('.receipt.json').relative_to(R).as_posix(),dict(records=len(rows),decoded_SHA256=h.hexdigest(),compressed_SHA256=io.sha(p),complete=True))
try:audit(root,small)
except AssertionError:cases+=1
else:raise AssertionError('consistent invalid algebra accepted')
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1054*')if p.is_file()]+['reports/E1054_SOURCE_FREE_PROBABILITY_ARGUMENT.md',io.SPEC,io.REG,'experiments/E1054_INDEPENDENT_POSITION_MIXTURE_PROTOCOL.md']
io.write('data/metadata/E1054_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,bindings={p:io.sha(p)for p in paths},source_inputs=0,native_inputs=0,original_E1053_not_replayed=True))
print('E1054 scientific qualification PASS; exact hand tables, full small family and actor/ledger faults.')
