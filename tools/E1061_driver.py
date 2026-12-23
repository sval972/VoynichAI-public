from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1061_io as io
from tools.E1010_process_tree_v2 import stop_tree
def verify_ledger(path,c,projection):
 grid=c.get('grid',dict(i=list(range(1,100)),j=list(range(1,201))));wanted=[(i,j)for i in grid['i']for j in grid['j']];seen=0;counts={'VALID':0,'R1_RANGE':0,'R2_RANGE':0}
 assert io.local(path).stat().st_size<=16*2**20
 with io.local(path).open('rb')as f:
  for line in f:
   assert 0<len(line)<=4096 and line.endswith(b'\n')and seen<len(wanted);v=json.loads(line);assert(type(v['i'])is int and type(v['j'])is int and(v['i'],v['j'])==wanted[seen]);assert v['status']in counts;counts[v['status']]+=1;seen+=1
   assert set(v)=={'i','j','p','d1','status'}|({'model'}if v['status']=='VALID'else set())
 assert seen==len(wanted)==projection['candidate_count']and counts==projection['counts'];return True
def run(path,out,owned=False):
 c=io.config(path,owned);before=io.sha(path)
 if owned:assert io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:assert out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1061_worker.py'),role,path,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else c['problem']['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
   if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
    lp=io.local(v['ledger']['path']);assert owned and lp.is_relative_to(io.local(io.BASE+'/qualification'))
    if fault=='ledger_missing':lp.unlink()
    elif fault=='ledger_mutation':
     with lp.open('ab')as f:f.write(b'OWNED')
    else:
     with lp.open('r+b')as f:f.truncate(max(0,lp.stat().st_size-2))
  if fault=='input_mutation':
   assert owned and io.local(path).is_relative_to(io.local(io.BASE+'/qualification'))
   saved=path+'.before_owned_mutation.json';io.local(saved).open('xb').write(io.local(path).read_bytes());changed=io.read(path);changed['owned_mutation_marker']=True;io.local(path).write_text(json.dumps(changed,indent=2)+'\n',encoding='utf8',newline='\n')
 status='PASS_SCOPED_PROVENANCE';p=None;equal=None
 if len(values)!=2:status='PARTIAL_REQUIRED_ACTOR'
 else:
  try:
   assert io.sha(path)==before and all(v['input_identity_after']for v in values)
   for v in values:
    l=v['ledger'];assert io.local(l['path']).is_relative_to(io.local(out))and io.local(l['path']).stat().st_size==l['bytes']and io.sha(l['path'])==l['SHA256']and l['rows']==v['projection']['candidate_count'];assert verify_ledger(l['path'],c,v['projection'])
   assert values[0]['ledger']['SHA256']==values[1]['ledger']['SHA256']and io.canonical(values[0]['projection'])==io.canonical(values[1]['projection']);p=values[0]['projection'];equal=True
  except Exception:status='NOT_READY_DISAGREEMENT_OR_IDENTITY';p=None;equal=None
 files=[path]+[p.relative_to(R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in files}
 return dict(utc=io.now(),P0=status,P1='EXACT_SOURCE_FREE_CALIBRATION_MODELS_AGREED'if p is not None else'UNASSESSED',prediction_pass=None if p is None else p['primary'],projection=p,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,inputs_identity_after=before==io.sha(path),actual_reviewer_data_used=False)
