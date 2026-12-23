from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1029_io as io
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.source();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==io.config()
 io.local(out).mkdir(exist_ok=False);actors=[];values=[];before={c[k]:io.sha(c[k]) for k in ['raw','original']}
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role) if owned else None;timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1029_worker.py'),role,config,dest]+(['OWNED'] if owned else []),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline' else 20)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=4*2**20;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  p=io.local(out+'/'+role+'_ledger.jsonl')
  if fault=='ledger_missing':p.unlink()
  elif fault=='ledger_mutation':
   with p.open('ab') as f:f.write(b'owned')
  elif fault=='ledger_truncation':
   with p.open('r+b') as f:f.truncate(p.stat().st_size-1)
  elif fault=='input_mutation':
   with io.local(c['raw']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_MANAGED_LOCATOR_CONTRACT';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection'] or values[0]['frame']!=values[1]['frame']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   full=[]
   for v in values:
    d=v['ledger'];path=io.local(d['path']);assert path.is_relative_to(io.local(out)) and path.stat().st_size==d['bytes']<=2**21 and io.sha(d['path'])==d['SHA256'];raw=path.read_bytes();r=io.read(d['path']);assert io.canonical(r)==raw and r==dict(frame=v['frame'],projection=v['projection']) and v['source_bindings']==before
    if v['projection'] is not None:
     p=v['projection'];assert all(val is True for val in v['frame']['checks'].values())
     if p['window'] is not None:assert p['omitted_scalars']==0 and p['window_scalars']==len(p['window'])<=16384 and len(p['window'].encode('utf8'))<=16384 and __import__('hashlib').sha256(p['window'].encode('utf8')).hexdigest()==p['window_UTF8_SHA256']
    full.append(raw)
   assert full[0]==full[1] and all(io.sha(p)==h for p,h in before.items());equal=True;projection=values[0]['projection']
   if projection is not None:P1='DOCUMENTARY_REPRESENTATION_READY' if projection['complete_admitted_representation'] and not projection['explicit_tool_or_service_error'] else 'SOURCE_UNAVAILABLE_TECHNICAL'
  except (AssertionError,OSError,ValueError,KeyError,TypeError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.source()
 paths=[config,c['raw'],c['original']]+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p) for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json','data/metadata/E1029_captured_source.json']})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['prediction_pass'],projection=projection,frame=None if not values else values[0]['frame'],complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_page_or_data_or_native_admission=True)
if __name__=='__main__':io.write(io.BASE+'/mechanical_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1029 whole documentary mechanical audit ended; source not yet human viewed; no data opened.')
