from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1047_io as io
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config);p=c['problem']
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before={role:io.sha(d['path'])for role,d in p['inputs'].items()};actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1047_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else p['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=1048576;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  if fault in ['ledger_missing','ledger_mutation','ledger_truncation']and ok:
   path=io.local(v['ledger']['path'])
   if fault=='ledger_missing':path.unlink()
   elif fault=='ledger_mutation':
    with path.open('ab')as f:f.write(b'OWNED')
   else:
    with path.open('r+b')as f:f.truncate(max(0,path.stat().st_size//2))
  elif fault=='input_mutation':
   with io.local(p['inputs'][role]['path']).open('ab')as f:f.write(b'OWNED')
 P0='PASS_SCOPED_PROVENANCE';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
 else:
  try:
   assert all(v['status']=='COMPLETE'and v['inputs_identity_after']for v in values);io.after(p);assert before=={role:io.sha(d['path'])for role,d in p['inputs'].items()}and io.local(p['inputs']['A']['path']).read_bytes()==io.local(p['inputs']['B']['path']).read_bytes()
   for v in values:
    d=v['ledger'];assert io.local(d['path']).is_relative_to(io.local(out))and io.sha(d['path'])==d['SHA256']and io.read(d['path'])==dict(projection=v['projection'])
   assert values[0]['projection']==values[1]['projection'];projection=values[0]['projection'];equal=True
   if projection['status']=='COMPLETE':assert projection['source_text'].encode('utf8')==io.local(p['inputs']['A']['path']).read_bytes()and json.loads(projection['quoted_ascii'])==projection['source_text']and projection['quoted_ascii'].endswith('\n')and len(projection['quoted_ascii'].encode('ascii'))<=p['quoted_view_cap']
   else:assert projection['source_text']is None and projection['quoted_ascii']is None
  except (AssertionError,OSError,ValueError,KeyError,TypeError):P0='NOT_READY_ACTOR_DISAGREEMENT';projection=None;equal=None
 if not owned:io.inputs()
 paths=[config]+[d['path']for d in p['inputs'].values()]+[f.relative_to(R).as_posix()for f in io.local(out).rglob('*')if f.is_file()];bindings={f:io.sha(f)for f in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({f:io.sha(f)for f in [io.FREEZE,io.BASE+'/launch_permit.json']})
 return dict(utc=io.now(),P0=P0,P1='IMMUTABLE_MECHANICAL_PROSE_AUDIT_ONLY',prediction_pass=None,projection=projection,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,inputs_identity_after=before=={role:io.sha(d['path'])for role,d in p['inputs'].items()},semantic_observers=0,no_other_member_or_network_or_corpus_input=True)
if __name__=='__main__':io.write(io.BASE+'/mechanical_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1047 mechanical cached prose audit ended; no source prose/example displayed.')
