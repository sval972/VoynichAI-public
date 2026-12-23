from pathlib import Path
import sys,os,subprocess,json
from tools import E1056_io as io
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config);spec=c['problem'];io.validate(spec,owned)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.verify();io.guard('OP_E1056_launch_gate_v1');assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before=io.sha(spec['source']);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'_stdout.bin').open('xb')as stdout,io.local(out+'/'+role+'_stderr.bin').open('xb')as stderr:
   cmd=[io.BUNDLED,'-B','-X','utf8',str(io.R/'tools/E1056_worker.py'),role,config,dest]+(['OWNED']if owned else[]);child=subprocess.Popen(cmd,cwd=io.R,env=io.env(),stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else spec['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  terminal=out+'/'+role+'_terminal.json';io.write(terminal,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup,command=cmd));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=spec['result_cap'];actors.append(dict(role=role,result=dest,terminal=terminal,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
   if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
    p=io.local(v['ledger']['path']);assert p.is_relative_to(io.local(out))
    if fault=='ledger_missing':p.unlink()
    elif fault=='ledger_mutation':
     with p.open('ab')as f:f.write(b'OWNED')
    else:
     with p.open('r+b')as f:f.truncate(max(0,p.stat().st_size-len(os.linesep.encode())-1))
  if fault=='input_mutation':
   with io.local(spec['source']).open('ab')as f:f.write(b'OWNED')
 P0='PASS_SCOPED_PROVENANCE';P1='UNASSESSED';projection=None;agreement=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
 else:
  try:
   io.after(spec);assert before==io.sha(spec['source'])and all(v['source_identity_after']for v in values)
   for v in values:
    d=v['ledger'];assert io.local(d['path']).is_relative_to(io.local(out))and io.local(d['path']).stat().st_size<=spec['result_cap']and io.sha(d['path'])==d['SHA256']and io.read(d['path'])==dict(status=v['status'],projection=v['projection'])
    assert v['status']in ['COMPLETE','CONTRACT_REFUSAL']and(v['projection']is None)==(v['status']=='CONTRACT_REFUSAL')
   agreement=values[0]['status']==values[1]['status']and(values[0]['projection']is None or values[0]['projection']['common']==values[1]['projection']['common'])
   if agreement and values[0]['status']=='COMPLETE':
    projection=values[0]['projection']['common'];assert projection['named_entry_count']==len(projection['entries'])and projection['zero_named_entries']==(not projection['entries']);P1='DIRECTORY_AGREED'
  except Exception:P0='NOT_READY_PROVENANCE';projection=agreement=None
 if not owned:io.verify()
 paths=[config]+[p.relative_to(io.R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['zero_named_entries'],projection=projection,complete_common_ledgers_identical=agreement,actors=actors,bindings=bindings,all_owned_children_ended=True,source_identity_after=before==io.sha(spec['source']),page_or_attachment_body_views=0,attachment_retrieval_API_calls=0,network_source_requests=0,whole_native_library_operations='NOT_TRACED',same_source_not_independent_document=True)
