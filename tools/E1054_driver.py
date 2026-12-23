"""Two process actors and complete, ordered, bounded ledger audit."""
from pathlib import Path
import sys,subprocess,itertools,gzip,hashlib,os
from fractions import Fraction as F
from tools import E1054_io as io
def audit(root,spec):
 expected=(list(k)for n in spec['lengths']for k in itertools.product(spec['numerators'],repeat=n));counts=dict(profiles=0,zero_delta=0,positive_delta=0,negative_delta=0,constant_profiles=0,constant_independent=0,strictly_nondegenerate_profiles=0);low=None;high=None;witness=None
 with gzip.open(root/'A_laws.jsonl.gz','rb')as aa,gzip.open(root/'B_laws.jsonl.gz','rb')as bb:
  hs=[hashlib.sha256(),hashlib.sha256()];sizes=[0,0]
  for k in expected:
   ba=aa.readline(8193);b=bb.readline(8193);assert ba==b and ba.endswith(b'\n')and len(ba)<=8192
   for j,x in enumerate([ba,b]):hs[j].update(x);sizes[j]+=len(x);assert sizes[j]<24*2**20
   r=io.json.loads(ba);assert io.encoded(r)==ba and r['profile']==k
   q=[F(*x)for x in r['joint']];rows=[F(*x)for x in r['rows']];cols=[F(*x)for x in r['columns']];d=F(*r['delta']);tv=F(*r['TV'])
   assert len(q)==4 and len(rows)==len(cols)==2 and min(q)>=0 and sum(q)==1
   assert rows==[q[0]+q[1],q[2]+q[3]]and cols==[q[0]+q[2],q[1]+q[3]]
   assert d==q[3]-rows[1]*cols[1]==q[0]*q[3]-q[1]*q[2]and tv==2*abs(d)and type(r['independent'])is bool and r['independent']==(d==0)
   counts['profiles']+=1;counts['zero_delta'if d==0 else 'positive_delta'if d>0 else 'negative_delta']+=1
   if len(set(k))==1:counts['constant_profiles']+=1;counts['constant_independent']+=r['independent']
   if all(0<x<4 for x in k):counts['strictly_nondegenerate_profiles']+=1
   if low is None or d<low:low=d
   if high is None or d>high:high=d
   if k==spec['primary_profile']:witness=r
  assert aa.read(1)==bb.read(1)==b''
 for j,role in enumerate(['A','B']):
  receipt=io.read((root/(role+'_laws.jsonl.receipt.json')).relative_to(io.R).as_posix());assert receipt['records']==counts['profiles']and receipt['decoded_SHA256']==hs[j].hexdigest()and receipt['compressed_SHA256']==io.sha(root/(role+'_laws.jsonl.gz'))and receipt['complete']
 pack=lambda x:[x.numerator,x.denominator]
 return dict(counts=counts,min_delta=pack(low),max_delta=pack(high),primary_witness=witness,primary_prediction_pass=witness is not None and witness['delta']==spec['primary_delta']and witness['TV']==spec['primary_TV']and not witness['independent'],secondary_prediction_pass=counts['constant_profiles']==counts['constant_independent'],complete_ledgers_identical=True,logical_profile_rows=counts['profiles'],decoded_ledger_bytes=sizes,decoded_ledger_SHA256=hs[0].hexdigest())
def run(config):
 c=io.read(config);root=io.local(c['root']);root.mkdir(exist_ok=False);actors=[]
 for role in ['A','B']:
  stdout=root/(role+'_stdout.bin');stderr=root/(role+'_stderr.bin')
  with stdout.open('xb')as out,stderr.open('xb')as err:
   p=subprocess.Popen([sys.executable,'-B','-X','utf8',str(io.R/'tools/E1054_worker.py'),config,role],cwd=io.R,stdout=out,stderr=err);timeout=False
   try:code=p.wait(timeout=c['spec']['actor_timeout_seconds'])
   except subprocess.TimeoutExpired:timeout=True;p.kill();code=p.wait()
  path=root/(role+'_terminal.json');terminal=dict(role=role,parent_pid=os.getpid(),child_pid=p.pid,returncode=code,timeout=timeout,child_ended=True,stdout_SHA256=io.sha(stdout),stderr_SHA256=io.sha(stderr));io.write(path.relative_to(io.R).as_posix(),terminal);actors.append(terminal)
 result=None;failure=None
 try:
  assert all(x['returncode']==0 and not x['timeout']for x in actors)
  result=audit(root,c['spec']);assert result['counts']['profiles']==c['spec']['expected_profiles']
 except (AssertionError,ValueError,FileNotFoundError,EOFError,TypeError,KeyError)as e:failure=type(e).__name__
 out=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE'if result is not None and failure is None else 'FAIL_INDEPENDENT_CONTRACT',P1='CONSTRUCTED_POPULATION_LAWS_ONLY'if failure is None else 'UNASSESSED',projection=result if failure is None else None,prediction_pass=result['primary_prediction_pass']if failure is None else None,secondary_prediction_pass=result['secondary_prediction_pass']if failure is None else None,actors=actors,all_owned_children_ended=True,failure_class=failure,source_inputs=0,native_inputs=0)
 bindings={config:io.sha(config)}
 for p in root.iterdir():
  if p.is_file():bindings[p.relative_to(io.R).as_posix()]=io.sha(p)
 out['bindings']=bindings;io.write(root.parent.as_posix().replace(io.R.as_posix()+'/','')+'/'+root.name+'_audit.json',out);return out
