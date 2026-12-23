from pathlib import Path
import sys,os,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1053_io as io
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config);p=c['problem'];io.validate(p,owned)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before={r:io.sha(d['path'])for r,d in p['inputs'].items()};actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1053_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else p['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=p['result_byte_cap'];actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
   if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
    path=io.local(v['ledger']['path'])
    if fault=='ledger_missing':path.unlink()
    elif fault=='ledger_mutation':
     with path.open('ab')as f:f.write(b'OWNED')
    else:
     body=path.read_bytes();suffix=b'}'+os.linesep.encode('ascii');assert body.endswith(suffix)
     with path.open('r+b')as f:f.truncate(len(body)-len(suffix))
  if fault=='input_mutation':
   with io.local(p['inputs'][role]['path']).open('ab')as f:f.write(b'OWNED')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_HTML_CONTRACT';projection=equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 else:
  try:
   io.after(p);assert before=={r:io.sha(d['path'])for r,d in p['inputs'].items()}and all(v['inputs_identity_after']for v in values)and io.local(p['inputs']['A']['path']).read_bytes()==io.local(p['inputs']['B']['path']).read_bytes()
   for v in values:
    d=v['ledger'];assert io.local(d['path']).is_relative_to(io.local(out))and io.local(d['path']).stat().st_size<=p['result_byte_cap']and io.sha(d['path'])==d['SHA256']and io.canonical(io.read(d['path']))==io.canonical(dict(status=v['status'],projection=v['projection']))
   assert values[0]['status']==values[1]['status']and io.canonical(values[0]['projection'])==io.canonical(values[1]['projection']);projection=values[0]['projection'];equal=True
   if projection is not None:
    assert all(v['status']=='COMPLETE'for v in values)and projection['raw_bytes']==p['inputs']['A']['bytes']and projection['raw_SHA256']==p['inputs']['A']['SHA256']
    if projection['status']=='COMPLETE':
     text=io.local(p['inputs']['A']['path']).read_bytes().decode('utf8','strict');last=0
     for i,row in enumerate(projection['anchors']):
      a,b=row['span'];assert type(a)is int and type(b)is int and last<=a<b<=len(text)and row['ordinal']==i and text[a:b]==row['raw_starttag']and row['href_values']==[v for k,v in row['attributes']if k=='href'];last=b
     P1='CACHED_VERSION_BOUND_ANCILLARY_POINTER_ONLY'if projection['prediction_pass']else'NO_ELIGIBLE_ANCILLARY_IN_SNAPSHOT'
    else:assert projection['prediction_pass']is None and projection['anchors']is None;P1=projection['status']
   else:assert all(v['status']=='CONTRACT_REFUSAL'for v in values)
  except Exception:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED';projection=equal=None
 if not owned:io.inputs()
 paths=[config]+[d['path']for d in p['inputs'].values()]+[f.relative_to(R).as_posix()for f in io.local(out).rglob('*')if f.is_file()];bindings={f:io.sha(f)for f in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({f:io.sha(f)for f in [io.FREEZE,io.BASE+'/launch_permit.json']})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['prediction_pass'],projection=projection,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,inputs_identity_after=before=={r:io.sha(d['path'])for r,d in p['inputs'].items()},network_calls=0,no_source_prose_paper_data_or_native_admission=True,shared_cache_not_independent_document=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1053 cached ancillary metadata analysis ended; no source prose or linked access.')
