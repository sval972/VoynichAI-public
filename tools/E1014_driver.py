from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1014_io as io
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==dict(inputs=io.read(io.SPEC)['inputs'],root=io.read(io.SPEC)['root_tree_SHA1'],expected_rows=36)
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1014_worker.py'),role,config,dest]+(['OWNED'] if owned else []),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if owned and c.get('faults',{}).get(role)=='deadline' else 20)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  fault=c.get('faults',{}).get(role) if owned else None
  if fault=='file_missing':io.local(out+'/'+role+'_classification.jsonl').unlink()
  if fault=='file_mutation':
   with io.local(out+'/'+role+'_classification.jsonl').open('ab') as f:f.write(b'owned')
  if fault=='input_mutation':
   with io.local(c['inputs'][role]['path']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_CACHED_METADATA_CONTRACT';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   full=[]
   for v in values:
    e=v['ledger'];p=io.local(e['path']);assert p.is_relative_to(io.local(out)) and p.stat().st_size==e['bytes']<=2**20 and io.sha(e['path'])==e['SHA256'];b=p.read_bytes();rows=[json.loads(line) for line in b.splitlines(keepends=True)];assert b''.join(io.canonical(r) for r in rows)==b and len(rows)==v['projection']['node_count'] and [r['index'] for r in rows]==list(range(len(rows))) and all(type(r['match'])is bool and set(r)=={'index','match'} for r in rows) and sum(r['match'] for r in rows)==v['projection']['match_count']
    selected=v['projection']['matches']
    if selected is None:assert v['projection']['match_count']>20 and v['projection']['primary'] is None
    else:
     assert [r['index'] for r in selected]==[r['index'] for r in rows if r['match']];expected=len(selected)==1 and selected[0]['type']=='blob' and selected[0]['mode'] in ['100644','100755'] and selected[0]['size_present'] is True and selected[0]['reported_size']>0;assert expected==v['projection']['primary']
    d=c['inputs'][v['role']];assert io.sha(d['path'])==d['path_SHA256'] and io.sha(d['receipt'])==d['receipt_SHA256'];full.append(b)
   assert full[0]==full[1];equal=True;projection=values[0]['projection'];P1='UNIQUE_LITERAL_PYTHON_STROKE_CODE_LEAD_ONLY' if projection['primary'] is True else 'LITERAL_CODE_LEAD_NOT_UNIQUE_READY' if projection['primary'] is False else 'NOT_READY_MATCH_CAP'
  except (AssertionError,OSError,ValueError,KeyError,TypeError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+[d[k] for d in c['inputs'].values() for k in ['path','receipt']]+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],projection=projection,complete_classification_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_blob_code_reading_execution_or_native_admission=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1014 cached literal metadata audit ended; no source name or blob displayed.')
