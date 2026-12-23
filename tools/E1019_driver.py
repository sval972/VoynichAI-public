from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1019_io as io
from tools.E1019_worker import summarize
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==io.config()
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role) if owned else None;timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1019_worker.py'),role,config,dest]+(['OWNED'] if owned else []),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline' else 10)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  p=io.local(out+'/'+role+'_ledger.jsonl')
  if fault=='ledger_missing':p.unlink()
  elif fault=='ledger_mutation':
   with p.open('ab') as f:f.write(b'owned')
  elif fault=='ledger_truncation':
   with p.open('r+b') as f:f.truncate(p.stat().st_size-1)
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_LIMIT_CERTIFICATE';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   full=[]
   for v in values:
    d=v['ledger'];p=io.local(d['path']);assert p.is_relative_to(io.local(out)) and p.stat().st_size==d['bytes']<=262144 and io.sha(d['path'])==d['SHA256'];raw=p.read_bytes();rows=[json.loads(line) for line in raw.splitlines(keepends=True)];assert b''.join(io.canonical(r) for r in rows)==raw and summarize(rows,c)==v['projection']
    from fractions import Fraction as F
    for row in rows:
     e=F(*row['epsilon']);q=F(*row['q']);qe=q*e;assert e>0 and row['source']==[[[0,1],[0,1]],[[qe.numerator,qe.denominator],[1,1]],[row['epsilon'],[2,1]]]
     assert row['normalized']==[[[0,1],[1,1]],[row['q'],[1,2]],[[1,1],[0,1]]] and row['spans']==[row['epsilon'],[2,1]] and row['max_coordinate_distance']==row['epsilon'] and row['analytic_identity'] is True
    full.append(raw)
   assert full[0]==full[1];equal=True;projection=values[0]['projection'];P1='SOURCE_FREE_CONTINUITY_EXTENSION_NOT_UNIQUE' if projection['primary'] is False else 'SOURCE_FREE_FIXED_LIMITS_EQUAL'
  except (AssertionError,OSError,ValueError,KeyError,TypeError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],secondary_prediction_pass=None if projection is None else projection['secondary'],projection=projection,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_source_reads_or_E1017_repair=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1019 source-free finite limit certificates ended; no source or model scores.')
