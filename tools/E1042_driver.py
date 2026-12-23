from pathlib import Path
import sys,os,subprocess,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1042_io as io
from tools.E1042_audit_v1 import audit,descriptor
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config);p=c['problem']
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before={role:(io.sha(d['path']),io.sha(d['receipt']))for role,d in p['inputs'].items()};actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1042_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else p['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  normalized=fault[10:]if type(fault)is str and fault.startswith('preflight_')else fault
  if normalized in ['ledger_missing','ledger_mutation','ledger_truncation','receipt_missing','receipt_mutation','receipt_truncation']and ok:
   d=v['preflight']if fault.startswith('preflight_')else v['graphs']if v['graphs']is not None else v['preflight'];key='receipt'if normalized.startswith('receipt')else'path';path=io.local(d[key])
   if normalized.endswith('missing'):path.unlink()
   elif normalized.endswith('mutation'):
    with path.open('ab')as f:f.write(b'OWNED')
   else:
    with path.open('r+b')as f:f.truncate(max(0,path.stat().st_size//2))
  elif fault in ['construction_missing','construction_mutation','control_mutation']and ok:
   d=v['construction']['files'];path=io.local(d['control']if fault=='control_mutation'else d['certificate'])
   if fault=='construction_missing':path.unlink()
   else:
    with path.open('ab')as f:f.write(b'OWNED')
  elif fault=='input_mutation':
   with io.local(p['inputs'][role]['path']).open('ab')as f:f.write(b'OWNED')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_INTEGER_GROUPING_MODEL';value=None;pref_equal=graph_equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 else:
  try:
   assert all(v['inputs_identity_after']for v in values)and before=={role:(io.sha(d['path']),io.sha(d['receipt']))for role,d in p['inputs'].items()};io.after(p)
   if values[0]['status']in ['COMPLETE','CENSORED_LOGICAL_PAIR_BUDGET']:
    value,graph_equal=audit(values,p,out);pref_equal=True;P1='CENSORED_LOGICAL_PAIR_BUDGET'if graph_equal is None else'EXACT_INTEGER_GROUPING_MODEL_ONLY'
   else:
    for v in values:
     for key in ['preflight','graphs']:
      if v[key]is not None:
       stream=descriptor(v[key],p,out,True)
       if stream is not None:
        for row in stream:pass
  except (AssertionError,OSError,ValueError,KeyError,TypeError,zlib.error):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED';value=None
 if not owned:io.inputs()
 paths=[config]+[d[k]for d in p['inputs'].values()for k in ['path','receipt']]+[f.relative_to(R).as_posix()for f in io.local(out).rglob('*')if f.is_file()];bindings={f:io.sha(f)for f in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({f:io.sha(f)for f in [io.FREEZE,io.BASE+'/launch_permit.json']})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if value is None else value['primary'],secondary_prediction_pass=None if value is None else value['secondary'],projection=value,complete_preflight_ledgers_identical=pref_equal,complete_graph_ledgers_identical=graph_equal,actors=actors,bindings=bindings,all_owned_children_ended=True,inputs_identity_after=before=={role:(io.sha(d['path']),io.sha(d['receipt']))for role,d in p['inputs'].items()},only_declared_TRAIN_integer_grouping_model=True,physical_or_native_reference_admission=False)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1042 exact TRAIN polyline-model audit ended; no raw geometry/character values displayed.')
