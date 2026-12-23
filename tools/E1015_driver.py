from pathlib import Path
import sys,os,subprocess,json,gzip
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1015_io as io
from tools.E991_ledger_io import equal_complete
from tools.E1010_process_tree_v2 import stop_tree
def actual_config():
 s=io.read(io.SPEC);return dict(problems={r:dict(input=s['inputs'][r],profile=s['profile'],pilot=s['pilot_inputs'][r],pilot_logical_SHA256=s['pilot_selection_logical_SHA256'],groups=26,group_size=20) for r in ['A','B']})
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==actual_config()
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1015_worker.py'),role,config,dest]+(['OWNED'] if owned else []),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if owned and c.get('faults',{}).get(role)=='deadline' else 30)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=16384;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  fault=c.get('faults',{}).get(role) if owned else None
  for typ in ['ledger','receipt']:
   path=out+'/'+role+('_selection.jsonl.gz' if typ=='ledger' else '_receipt.json')
   if fault==typ+'_missing':io.local(path).unlink()
   if fault==typ+'_mutation':
    with io.local(path).open('ab') as f:f.write(b'owned')
  if fault=='input_mutation':
   with io.local(c['problems'][role]['input']['path']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_COHORT_METADATA_CONTRACT';p=None;equal=None;coherent=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   ds=[v['ledger'] for v in values];receipts=[io.read(d['receipt']) for d in ds];assert equal_complete(*[io.local(d['path']) for d in ds],*receipts,131072)
   with gzip.open(io.local(ds[0]['path']),'rb') as f:raw=f.read(131073)
   assert len(raw)<=131072;rows=[json.loads(line) for line in raw.splitlines(keepends=True)];assert b''.join(io.canonical(row) for row in rows)==raw and len(rows)==receipts[0]['rows'];candidate=values[0]['projection'];expected=c['problems']['A']['groups']*2 if candidate['primary'] is True else 0;assert len(rows)==expected and candidate['selected_logical_SHA256']==receipts[0]['decoded_SHA256']
   if candidate['primary'] is True:
    assert candidate['role']==io.ROLE and candidate['payload_read_permission']=='CLOSED' and candidate['selected_pairs']==expected and candidate['disjoint_from_old8'] is True
    for i,r in enumerate(rows):assert r['ordinal']==i and r['group_ordinal']==i//2 and r['sample_position']==2+i%2 and r['role']==io.ROLE and r['payload_read_permission']=='CLOSED' and r['no_writer_identity_inferred'] is True and len(r['key'])==3 and r['key'][0]=='Latin'
    for field in ['image_index','stroke_index']:assert len({r[field] for r in rows})==expected
   for role in ['A','B']:
    for key in ['input','pilot']:
     d=c['problems'][role][key];assert io.sha(d['path'])==d['path_SHA256'] and io.sha(d['receipt'])==d['receipt_SHA256']
   p=candidate;equal=coherent=True;P1='DISJOINT_FIXED_DEVELOPMENT_REPLICATION_COHORT_PAYLOAD_CLOSED' if p['primary'] is True else 'FIXED_REPLICATION_COHORT_NOT_READY'
  except (AssertionError,OSError,ValueError,EOFError,TypeError,KeyError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+[d[k] for problem in c['problems'].values() for d in [problem['input'],problem['pilot']] for k in ['path','receipt']]+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if p is None else p['primary'],projection=p,complete_selection_ledgers_identical=equal,selection_digest_receipt_coherent=coherent,actors=actors,bindings=bindings,all_owned_children_ended=True,all_new_payload_permissions_CLOSED=True,later_model_predictions_not_executed=True,no_native_or_physical_admission=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1015 cached cohort metadata audit ended; no source names or payloads displayed.')
