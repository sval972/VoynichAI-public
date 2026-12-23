from pathlib import Path
import sys,os,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1033_io as io
from tools.E1033_data import load
from tools.E1033_worker import summarize
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))and all(io.local(e['path']).is_relative_to(io.local(io.BASE+'/qualification'))for e in c['inputs'].values())
 else:io.inputs();assert c==io.config()and config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 assert set(c['inputs'])=={'A','B'};io.local(out).mkdir(exist_ok=False);before={e['path']:io.sha(e['path'])for e in c['inputs'].values()};actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1033_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else 10)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll()is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file()and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  p=io.local(out+'/'+role+'_ledger.jsonl')
  if fault=='ledger_missing':p.unlink()
  elif fault=='ledger_mutation':
   with p.open('ab')as f:f.write(b'owned')
  elif fault=='ledger_truncation':
   with p.open('r+b')as f:f.truncate(p.stat().st_size-1)
  elif fault=='input_mutation':
   with io.local(c['inputs'][role]['path']).open('ab')as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_CACHED_PREFIX_CONTRACT';projection=None;equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   full=[]
   for v in values:
    d=v['ledger'];p=io.local(d['path']);assert p.is_relative_to(io.local(out))and p.stat().st_size==d['bytes']<=512*1024 and io.sha(d['path'])==d['SHA256'];raw=p.read_bytes();payload=json.loads(raw);assert io.canonical(payload)==raw and set(payload)=={'window_metadata','extraction','projection'}and payload['projection']==v['projection']
    role=v['role'];assert v['source_path']==c['inputs'][role]['path']and v['source_SHA256']==before[v['source_path']];window,meta=load(c['inputs'][role],role,c,owned);e=payload['extraction'];rows=e['candidates'];assert payload['window_metadata']==meta and len(rows)==e['candidate_count']<=128 and [r['index']for r in rows]==list(range(len(rows)))
    end=-1
    for r in rows:
     assert type(r['start'])is int and type(r['end'])is int and 0<=r['start']<r['end']<=len(window)and end<=r['start']and r['raw_literal']==window[r['start']:r['end']]and type(r['complete'])is bool and r['complete']==(r['end']<len(window))and type(r['eligible'])is bool;end=r['end']
    eligible=[r for r in rows if r['eligible']];assert e['eligible_count']==len(eligible)and e['primary']==bool(eligible)and e['selected_index']==(eligible[0]['index']if eligible else None)and e['selected_literal']==(eligible[0]['raw_literal']if eligible else None)and summarize(meta,e)==v['projection'];full.append(raw)
   assert full[0]==full[1]and all(io.sha(p)==h for p,h in before.items());equal=True;projection=values[0]['projection'];P1='FIRST_COMPLETE_LITERAL_PDF_LEAD_ONLY'if projection['primary']else'NO_ELIGIBLE_LITERAL_PDF_IN_OLD_PREFIX'
  except (AssertionError,OSError,ValueError,KeyError,TypeError,UnicodeError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+list(before)+[p.relative_to(R).as_posix()for p in io.local(out).rglob('*')if p.is_file()];bindings={p:io.sha(p)for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({p:io.sha(p)for p in[io.FREEZE,io.BASE+'/launch_permit.json']})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],projection=projection,complete_ledgers_identical=equal,actors=actors,bindings=bindings,all_owned_children_ended=True,no_closed_suffix_raw_source_view_network_or_PDF_access=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1033 cached exposed-prefix metadata audit ended; no source prose, closed suffix, unselected URL or external source displayed/accessed.')
