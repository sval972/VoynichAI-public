import os,subprocess,sys
from tools import E1095_io as io
from tools.E1010_process_tree_v2 import stop_tree

def run(config,out,owned=False):
 c=io.read(config);s=io.read(io.SPEC);source=c['source']
 if owned:assert io.local(source).is_relative_to(io.local(io.BASE+'/qualification'))
 assert io.sha(source)==c['source_SHA256']and io.local(source).stat().st_size==c['source_bytes']<=s['body_cap']
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'));io.verify(io.OWNED)
 else:io.verify();io.guard('OP_E1095_launch_gate_v1');assert config==io.BASE+'/analysis_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'_stdout.bin').open('xb')as stdout,io.local(out+'/'+role+'_stderr.bin').open('xb')as stderr:
   cmd=[sys.executable,'-B','-X','utf8',str(io.R/'tools/E1095_worker.py'),role,config,dest]+(['OWNED']if owned else[]);child=subprocess.Popen(cmd,cwd=io.R,env=io.env(),stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else s['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  term=out+'/'+role+'_terminal.json';io.write(term,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=s['private_result_cap'];actors.append(dict(role=role,result=dest,terminal=term,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid() and type(v['runtime_gate_pass']) is bool and type(v['reader_callback_entries']) is int and v['reader_callback_entries']==(1 if v['runtime_gate_pass'] else 0);values.append(v)
   if fault in ['ledger_missing','ledger_mutation','ledger_truncation']:
    p=io.local(v['ledger']['path']);assert p.is_relative_to(io.local(out))
    if fault=='ledger_missing':p.unlink()
    elif fault=='ledger_mutation':
     with p.open('ab')as f:f.write(b'OWNED')
    else:
     with p.open('r+b')as f:f.truncate(max(0,p.stat().st_size-2))
  if fault=='input_mutation':
   assert owned and io.local(source).is_relative_to(io.local(io.BASE+'/qualification'))
   with io.local(source).open('ab')as f:f.write(b'OWNED')
 P0='PASS_SCOPED_PROVENANCE';status='UNASSESSED';projection=None;agreement=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR'
 else:
  try:
   assert io.sha(source)==c['source_SHA256']
   for v in values:
    d=v['ledger'];assert io.local(d['path']).is_relative_to(io.local(out))and io.local(d['path']).stat().st_size<=s['private_result_cap'] and io.sha(d['path'])==d['SHA256']and io.read(d['path'])==dict(status=v['status'],projection=v['projection']);assert v['status'] in ['COMPLETE','CONTRACT_REFUSAL','PRE_READ_GATE_REFUSAL'] and (v['projection'] is None)==(v['status']!='COMPLETE')
   agreement=values[0]['status']==values[1]['status']and values[0]['projection']==values[1]['projection']
   if agreement:
    if values[0]['status']=='COMPLETE':projection=values[0]['projection'];status=projection['status']
    else:status='STATIC_BYTE_LINK_CONTRACT_REFUSAL'
   else:status='WITNESS_DISAGREEMENT'
  except Exception:P0='NOT_READY_PROVENANCE';projection=agreement=None
 paths=[config]+[p.relative_to(io.R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in paths};bindings[source]=c['source_SHA256']
 return dict(utc=io.now(),P0=P0,status=status,primary=None if projection is None else projection['primary'],projection=projection,complete_ledgers_identical=agreement,actors=actors,bindings=bindings,all_owned_children_ended=True,source_identity_after=io.sha(source)==c['source_SHA256'])
