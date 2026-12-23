from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1031_io as io
from tools.E1031_packet import load
from tools.E1031_worker import summarize
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.source();assert c==dict(source=io.SOURCE) and config==io.BASE+'/actual_config.json' and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in io.local(c['source']).parent.iterdir() if p.is_file()};actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role) if owned else None;timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1031_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline' else 20)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll()is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  p=io.local(out+'/'+role+'_ledger.jsonl')
  if fault=='ledger_missing':p.unlink()
  elif fault=='ledger_mutation':
   with p.open('ab')as f:f.write(b'owned')
  elif fault=='ledger_truncation':
   with p.open('r+b')as f:f.truncate(p.stat().st_size-1)
  elif fault=='input_mutation':
   with io.local(c['source']).open('ab')as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_COMPLETE_STATIC_LOCATOR';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   full=[]
   for v in values:
    d=v['ledger'];p=io.local(d['path']);assert p.is_relative_to(io.local(out)) and p.stat().st_size==d['bytes']<=8*2**20 and io.sha(d['path'])==d['SHA256'];raw=p.read_bytes();payload=json.loads(raw);assert io.canonical(payload)==raw and payload['projection']==v['projection'] and v['source_bindings']==before and set(payload)=={'blocks','selection','projection'}
    blocks=payload['blocks'];s=payload['selection']
    if blocks is not None:
     assert [r['index']for r in blocks]==list(range(len(blocks))) and s is not None and len(s['candidates'])==sum(r['kind']=='a'for r in blocks)
     assert [r['block_index']for r in s['candidates']]==[r['index']for r in blocks if r['kind']=='a']
     assert s['primary']==(bool(s['identity_indices'])and len(s['distinct_eligible_literals'])==1)
    else:assert s is None
    assert summarize(load(c['source']),blocks,s)==v['projection'];full.append(raw)
   after={p.relative_to(R).as_posix():io.sha(p.relative_to(R)) for p in io.local(c['source']).parent.iterdir() if p.is_file()};assert full[0]==full[1] and after==before;equal=True;projection=values[0]['projection'];P1='UNIQUE_STATIC_BUNDLE_LITERAL_ONLY'if projection['primary']is True else'NO_UNIQUE_STATIC_BUNDLE_LITERAL'if projection['primary']is False else'NOT_READY_COMPLETE_STATIC_LOCATOR'
  except (AssertionError,OSError,ValueError,KeyError,TypeError,UnicodeError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.source()
 paths=[config]+list(before)+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json']})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],projection=projection,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_linked_resource_data_or_native_admission=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1031 complete static-page metadata audit ended; no raw source or unselected links displayed.')
