from pathlib import Path
import sys,os,subprocess,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1018_io as io
from tools.E1018_data import load,ledger,summarize
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==io.config()
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 source_paths=[d[k][key] for d in c['inputs'].values() for k in ['documents','pixels'] for key in ['path','receipt']]+[e['path'] for d in c['inputs'].values() for e in d['planes']];before={p:io.sha(p) for p in source_paths if io.local(p).is_file()}
 for role in ['A','B']:
  dest=out+'/'+role+'.json';timeout=False;cleanup=None;fault=c.get('faults',{}).get(role) if owned else None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1018_worker.py'),role,config,dest]+(['OWNED'] if owned else []),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline' else 30)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  if fault in ['ledger_missing','ledger_mutation','receipt_missing','receipt_mutation']:
   p=out+'/'+role+('_domain.jsonl.gz' if fault.startswith('ledger') else '_domain_receipt.json')
   if fault.endswith('missing'):io.local(p).unlink()
   else:
    with io.local(p).open('ab') as f:f.write(b'owned')
  if fault=='input_mutation':
   with io.local(c['inputs'][role]['planes'][0]['path']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_COMPLETE_DOMAIN_CONTRACT';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   full=[]
   for v in values:
    assert io.local(v['ledger']['path']).is_relative_to(io.local(out)) and io.local(v['ledger']['receipt']).is_relative_to(io.local(out));rows,raw=ledger(v['ledger'],2**20);assert len(rows)==c['pair_count'] and summarize(rows)==v['projection'] and v['no_model_scores'] is True
    cases=load(c['inputs'][v['role']],c['pair_count'],c['dimensions'])
    # Third direct exact equality/occupancy checks audit every predicate, without normalization.
    for row,(points,plane,source) in zip(rows,cases):
     assert all(row[k]==val for k,val in source.items()) and row['rows']==len(points)
     constant=[]
     for j in [0,1]:
      a,b=points[0][j];constant.append(all(n*b==a*d for n,d in (p[j] for p in points)));assert row['axes'][j]['constant']==constant[-1]
     w,h=c['dimensions'];positions=[i for i,vv in enumerate(plane) if vv==0];columns={i%w for i in positions};lines={i//w for i in positions};valid=0<len(positions)<w*h and len(columns)>1 and len(lines)>1
     assert row['zero_count']==len(positions) and row['image_domain_valid']==valid and row['model_domain_valid']==(valid and not any(constant))
    full.append(raw)
   assert full[0]==full[1] and all(io.sha(p)==h for p,h in before.items());equal=True;projection=values[0]['projection'];P1='COMPLETE_CACHED_MODEL_DOMAIN_DIAGNOSTIC_ONLY'
  except (AssertionError,OSError,ValueError,KeyError,TypeError,EOFError,zlib.error):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+source_paths+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],secondary_prediction_pass=None if projection is None else projection['secondary'],projection=projection,complete_domain_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_scores_or_E1017_repair=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1018 complete cached domain audit ended; no raw sources or scores displayed.')
