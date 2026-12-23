from pathlib import Path
import sys,os,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1049_io as io
from tools.E1049_audit import audit
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config);p=c['problem'];io.validate(p,owned)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before={r:(io.sha(d['path']),io.sha(d['receipt']))for r,d in p['inputs'].items()};actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1049_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else p['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=16384;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
   if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
    path=io.local(v['ledgers']['contributions']['path'])
    if fault=='ledger_missing':path.unlink()
    elif fault=='ledger_mutation':
     with path.open('ab')as f:f.write(b'OWNED')
    else:
     with path.open('r+b')as f:f.truncate(max(0,path.stat().st_size//2))
  if fault=='input_mutation':
   with io.local(p['inputs'][role]['path']).open('ab')as f:f.write(b'OWNED')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_SOURCE_CONTRACT';value=equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 else:
  try:
   io.after(p);assert all(v['inputs_identity_after']for v in values)
   if values[0]['status']in ['COMPLETE','CENSORED_LOGICAL_TERMS']:value,equal=audit(values,p,out);P1='CENSORED_LOGICAL_TERMS'if value is None else'EXACT_CROSSED_GROUP_VARIATION_ONLY'
  except Exception:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED';value=equal=None
 if not owned:
  io.inputs()
  if value is not None:assert value['sums_of_squares']['repetition']==[92,1]
 paths=[config]+[d[k]for d in p['inputs'].values()for k in ['path','receipt']]+[f.relative_to(R).as_posix()for f in io.local(out).rglob('*')if f.is_file()];bindings={f:io.sha(f)for f in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({f:io.sha(f)for f in [io.FREEZE,io.BASE+'/launch_permit.json']})
 after={r:(io.sha(d['path']),io.sha(d['receipt']))for r,d in p['inputs'].items()}
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if value is None else value['primary'],secondary_prediction_pass=None if value is None else value['secondary'],projection=value,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,inputs_identity_after=before==after,physical_or_native_reference_admission=False)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1049 recorded TRAIN crossed variation diagnostic ended; no source record views.')
