from pathlib import Path
import sys,os,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1013_io as io
from tools.E1010_process_tree_v2 import stop_tree
from tools.E1013_audit_ledger import check
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==dict(inputs=io.read(io.SPEC)['inputs'])
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   args=[sys.executable,'-B','-X','utf8',str(R/'tools/E1013_worker.py'),role,config,dest]+(['OWNED'] if owned else []);child=subprocess.Popen(args,cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if owned and c.get('faults',{}).get(role)=='deadline' else 30)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=32768;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  fault=c.get('faults',{}).get(role) if owned else None
  if fault=='file_missing':io.local(out+'/'+role+'_ledger.jsonl').unlink()
  if fault=='file_mutation':
   with io.local(out+'/'+role+'_ledger.jsonl').open('ab') as f:f.write(b'owned')
  if fault=='input_mutation':
   with io.local(c['inputs'][role]['trajectories']['path']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='UNASSESSED';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT'
 elif values[0]['status']=='UNAVAILABLE':P1='NOT_READY_INPUT_CONTRACT'
 else:
  try:
   full=[]
   for v in values:
    assert io.local(v['ledger']['path']).is_relative_to(io.local(out));full.append(check(v,c['inputs'][v['role']]))
    for e in [c['inputs'][v['role']]['trajectories'],c['inputs'][v['role']]['pixel_ledger']]+c['inputs'][v['role']]['samples']:assert io.sha(e['path'])==e['SHA256'] and io.local(e['path']).stat().st_size==e['bytes']
   assert full[0]==full[1];equal=True;projection=values[0]['projection'];P1='NOT_READY_GEOMETRIC_MODEL_CONTRACT' if projection is None else 'FIXED_DEVELOPMENT_PAIRING_UNIQUELY_FAVORED' if projection['primary'] else 'FIXED_DEVELOPMENT_PAIRING_NOT_UNIQUE_BEST'
  except (AssertionError,OSError,ValueError,TypeError,KeyError,ZeroDivisionError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+[e['path'] for d in c['inputs'].values() for e in [d['trajectories'],d['pixel_ledger']]+d['samples']]+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],secondary_prediction_pass=None if projection is None else projection['secondary'],projection=projection,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,human_source_views=0,no_physical_native_or_decipherment_admission=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1013 fixed geometric compatibility audit ended; no source image or coordinate displayed.')
