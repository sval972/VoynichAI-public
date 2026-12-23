from pathlib import Path
import sys,os,subprocess,itertools,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1039_io as io
from tools.E1039_container import rows
from tools.E1039_verify_record import verify as verify_record
from tools.E1010_process_tree_v2 import stop_tree
def audit_one(v,p,out):
 d=v['records'];assert io.local(d['path']).is_relative_to(io.local(out))and io.local(d['receipt']).is_relative_to(io.local(out))and io.sha(d['path'])==d['path_SHA256']and io.sha(d['receipt'])==d['receipt_SHA256'];r=io.read(d['receipt']);assert type(r)is dict and set(r)==set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())and type(r['compressed_bytes'])is int and 0<=r['compressed_bytes']<=p['ledger_compressed_cap']+1 and io.local(d['path']).stat().st_size==r['compressed_bytes']and io.sha(d['path'])==r['compressed_SHA256']
 for key,cap in [('rows',p['record_cap']),('decoded_bytes',p['ledger_logical_cap'])]:assert type(r[key])is int and 0<=r[key]<=cap
 if r['status']=='INCOMPLETE_CONTAINER':assert v['status']=='CONTRACT_REFUSAL'and v['projection']is None;return None,r,None
 if v['status']=='COMPLETE':assert r['status']=='COMPLETE'
 else:assert r['status']=='INCOMPLETE_SOURCE_PARSE'and v['projection']is None
 raw=io.local(p['inputs'][v['role']]['path']).read_bytes();from importlib import import_module
 stats=import_module('tools.E1039_stats_'+('B'if v['role']=='A'else'A')).Stats();cursor=line_index=ordinal=0
 for row in rows(d['path'],r,p,allow_partial=True):cursor,line_index=verify_record(row,raw,p,ordinal,cursor,line_index);stats.add(row);ordinal+=1
 if v['status']=='COMPLETE':assert cursor==len(raw)and stats.finish(p)==v['projection']
 return d['path'],r,ordinal
def run(config,out,owned=False):
 c=io.read(config);p=c['problem']
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and out==io.BASE+'/run'
 io.local(out).mkdir(exist_ok=False);before={role:io.sha(d['path'])for role,d in p['inputs'].items()};actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';fault=c.get('faults',{}).get(role)if owned else None;timed=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb')as stdout,io.local(out+'/'+role+'.stderr').open('xb')as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1039_worker.py'),role,config,dest]+(['OWNED']if owned else[]),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if fault=='deadline'else p['actor_seconds'])
   except subprocess.TimeoutExpired:timed=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,returncode=code,child_ended=child.poll()is not None,timeout=timed,cleanup=cleanup));ok=code==0 and not timed and io.local(dest).is_file()and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid();values.append(v)
  if fault in ['ledger_missing','ledger_mutation','ledger_truncation']and ok:
   path=io.local(v['records']['path'])
   if fault=='ledger_missing':path.unlink()
   elif fault=='ledger_mutation':
    with path.open('ab')as f:f.write(b'OWNED')
   else:
    with path.open('r+b')as f:f.truncate(path.stat().st_size-1)
  elif fault in ['receipt_missing','receipt_mutation','receipt_truncation']and ok:
   path=io.local(v['records']['receipt'])
   if fault=='receipt_missing':path.unlink()
   elif fault=='receipt_mutation':
    with path.open('ab')as f:f.write(b'OWNED')
   else:
    with path.open('r+b')as f:f.truncate(max(0,path.stat().st_size//2))
  elif fault=='input_mutation':
   with io.local(p['inputs'][role]['path']).open('ab')as f:f.write(b'OWNED')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_TRAIN_RECORD_GRAMMAR';projection=None;equal=partial_equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 else:
  try:
   descriptors=[audit_one(v,p,out)for v in values];assert all(v['inputs_identity_after']for v in values)and before=={role:io.sha(d['path'])for role,d in p['inputs'].items()}and all(before[role]==d['SHA256']for role,d in p['inputs'].items())
   if values[0]['status']=='COMPLETE':
    assert all(d[0]is not None for d in descriptors);left,right=descriptors;sentinel=object()
    for a,b in itertools.zip_longest(rows(left[0],left[1],p),rows(right[0],right[1],p),fillvalue=sentinel):assert a is not sentinel and b is not sentinel and io.canonical(a)==io.canonical(b)
    assert left[1]==right[1];equal=True;projection=values[0]['projection'];P1='EXACT_TRAIN_GRAMMAR_MATRIX_ONLY'if projection['primary']is True else'COMPLETE_TRAIN_MATRIX_NONPASS'
   else:
    partial_equal=all(d[0]is not None for d in descriptors)
    if partial_equal:
     sentinel=object();left,right=descriptors
     for a,b in itertools.zip_longest(rows(left[0],left[1],p,True),rows(right[0],right[1],p,True),fillvalue=sentinel):
      if a is sentinel or b is sentinel or io.canonical(a)!=io.canonical(b):partial_equal=False
  except (AssertionError,OSError,ValueError,KeyError,TypeError,zlib.error):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+[d['path']for d in p['inputs'].values()]+[f.relative_to(R).as_posix()for f in io.local(out).rglob('*')if f.is_file()];bindings={f:io.sha(f)for f in paths}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({f:io.sha(f)for f in [io.FREEZE,io.BASE+'/launch_permit.json']})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if projection is None else projection['primary'],secondary_prediction_pass=None if projection is None else projection['secondary'],projection=projection,complete_ledgers_identical=equal,retained_partial_record_ledgers_identical=partial_equal,actors=actors,bindings=bindings,all_owned_children_ended=True,inputs_identity_after=before=={role:io.sha(d['path'])for role,d in p['inputs'].items()},only_declared_TRAIN_projection_parsed=True,provider_test_or_raw_combined_parser_inputs=False)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1039 full TRAIN-only record audit ended; no raw source values displayed.')
