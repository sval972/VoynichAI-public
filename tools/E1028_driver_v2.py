from pathlib import Path
import sys,os,subprocess,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1028_io as io
from tools.E1028_audit import check
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==io.config()
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 sources=[d[k][key] for d in c['inputs'].values() for k in ['documents','pixels'] for key in ['path','receipt']]+[e['path'] for d in c['inputs'].values() for e in d['planes']];before={p:io.sha(p) for p in sources if io.local(p).is_file()}
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role) if owned else None;timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1028_worker.py'),role,config,dest]+(['OWNED'] if owned else []),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline' else 30)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  for name in ['scores','groups']:
   for kind in ['ledger','receipt']:
    prefix=name+'_'+kind+'_';p=io.local(out+'/'+role+'_'+name+('.jsonl.gz' if kind=='ledger' else '_receipt.json'))
    if fault==prefix+'missing':p.unlink()
    elif fault==prefix+'mutation':
     with p.open('ab') as f:f.write(b'owned')
    elif fault==prefix+'truncation':
     with p.open('r+b') as f:f.truncate(p.stat().st_size//2 if kind=='receipt' else p.stat().st_size-1)
  if fault=='input_mutation':
   with io.local(c['inputs'][role]['planes'][0]['path']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_NEW_MODEL_COMPLETE_CONTRACT';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   full=[]
   for v in values:
    assert set(v['ledgers'])=={'scores','groups'} and v['new_model_not_original_repair'] is True
    for d in v['ledgers'].values():assert io.local(d['path']).is_relative_to(io.local(out)) and io.local(d['receipt']).is_relative_to(io.local(out))
    full.append(check(v,c,v['role']))
   assert full[0]==full[1] and all(io.sha(p)==h for p,h in before.items());equal=True;projection=values[0]['projection'];P1='NEW_CENTERED_CANVAS_DEVELOPMENT_PRIMARY_PASS' if projection['primary'] else 'NEW_CENTERED_CANVAS_DEVELOPMENT_PRIMARY_FAIL'
  except (AssertionError,OSError,ValueError,KeyError,TypeError,EOFError,ZeroDivisionError,zlib.error):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+sources+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],secondary_prediction_pass=None if projection is None else projection['secondary'],projection=projection,complete_score_group_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,new_model_not_original_E1017_repair=True,human_source_views=0)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1028 new centered canvas development audit ended; no raw source display or old score-path backfill.')
