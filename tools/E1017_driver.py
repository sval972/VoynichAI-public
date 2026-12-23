from pathlib import Path
import sys,os,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1017_io as io
from tools.E1017_worker import actual_config
from tools.E1017_audit import check
from tools.E991_ledger_io import equal_complete
from tools.E1010_process_tree_v2 import stop_tree
def run(config,out,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and out==io.BASE+'/run' and c==actual_config()
 io.local(out).mkdir(exist_ok=False);actors=[];values=[]
 for role in ['A','B']:
  dest=out+'/'+role+'.json';timeout=False;cleanup=None
  with io.local(out+'/'+role+'.stdout').open('xb') as stdout,io.local(out+'/'+role+'.stderr').open('xb') as stderr:
   child=subprocess.Popen([sys.executable,'-B','-X','utf8',str(R/'tools/E1017_worker.py'),role,config,dest]+(['OWNED'] if owned else []),cwd=R,stdout=stdout,stderr=stderr,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
   try:code=child.wait(timeout=.1 if owned and c.get('faults',{}).get(role)=='deadline' else 60)
   except subprocess.TimeoutExpired:timeout=True;cleanup=stop_tree(child,io.local(out+'/'+role+'_cleanup'));code=child.wait(timeout=2)
  tp=out+'/'+role+'_terminal.json';io.write(tp,dict(parent_pid=os.getpid(),child_pid=child.pid,child_ended=child.poll() is not None,returncode=code,timeout=timeout,cleanup=cleanup));ok=code==0 and not timeout and io.local(dest).is_file() and io.local(dest).stat().st_size<=65536;actors.append(dict(role=role,result=dest,terminal=tp,success=ok))
  if ok:
   v=io.read(dest);assert v['role']==role and v['pid']==child.pid and v['parent_pid']==os.getpid() and v['fixed_orientation']==4 and v['fixed_sample_value']==0;values.append(v)
  fault=c.get('faults',{}).get(role) if owned else None
  for name in ['documents','pixels','scores','groups']:
   for kind in ['ledger','receipt']:
    path=io.local(out+'/'+role+'_'+name+('.jsonl.gz' if kind=='ledger' else '_receipt.json'))
    if fault==name+'_'+kind+'_missing':path.unlink()
    if fault==name+'_'+kind+'_mutation':
     with path.open('ab') as f:f.write(b'owned')
  if fault=='plane_missing':io.local(out+'/'+role+'_assets/000_plane.bin').unlink()
  if fault=='plane_mutation':
   with io.local(out+'/'+role+'_assets/000_plane.bin').open('ab') as f:f.write(b'owned')
  if fault=='input_mutation':
   with io.local(c['inputs'][role]['members'][0]['path']).open('ab') as f:f.write(b'owned')
 P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_DERIVED_ARTIFACT_CONTRACT';p=None;formats_equal=None;planes_equal=None;scores_equal=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status'] or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 elif values[0]['status']=='COMPLETE':
  try:
   contents=[]
   for v in values:
    for d in v['ledgers'].values():assert io.local(d['path']).is_relative_to(io.local(out)) and io.local(d['receipt']).is_relative_to(io.local(out))
    contents.append(check(v,c['inputs'][v['role']],c['pair_count'],c['group_count'],c['dimensions']))
   assert contents[0]==contents[1] and set(values[0]['ledgers'])==set(values[1]['ledgers'])
   for name in values[0]['ledgers']:
    ds=[v['ledgers'][name] for v in values];rs=[io.read(d['receipt']) for d in ds];assert equal_complete(*[io.local(d['path']) for d in ds],*rs,8*2**20 if name in ['documents','scores'] else 2**20 if name=='pixels' else 131072)
   p=values[0]['projection'];formats_equal=True;planes_equal=True if p['pixel_ready']==c['pair_count'] else None;scores_equal=True if p['mapping_status']=='READY' else None;P1='FROZEN_MODEL_REPLICATION_PRIMARY_PASS' if p['primary'] is True else 'FROZEN_MODEL_REPLICATION_PRIMARY_FAIL' if p['primary'] is False else 'NOT_READY_FULL_COHORT_FORMAT_OR_MAPPING'
  except (AssertionError,OSError,ValueError,EOFError,TypeError,KeyError,ZeroDivisionError):P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 if not owned:io.inputs()
 paths=[config]+[e['path'] for d in c['inputs'].values() for e in d['members']]+[p.relative_to(R).as_posix() for p in io.local(out).rglob('*') if p.is_file()];bindings={p:io.sha(p) for p in paths if io.local(p).is_file()}
 if not owned:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({io.FREEZE:io.sha(io.FREEZE),io.BASE+'/launch_permit.json':io.sha(io.BASE+'/launch_permit.json')})
 return dict(utc=io.now(),P0=P0,P1=P1,prediction_pass=None if p is None else p['primary'],secondary_prediction_pass=None if p is None else p['secondary'],projection=p,complete_format_ledgers_identical=formats_equal,all_required_sample_planes_identical=planes_equal,complete_score_group_ledgers_identical=scores_equal,actors=actors,bindings=bindings,all_owned_children_ended=True,human_source_views=0,fixed_orientation=4,fixed_sample_value=0,no_refit_or_native_physical_decipherment_admission=True)
if __name__=='__main__':io.write(io.BASE+'/independent_audit.json',run(io.BASE+'/actual_config.json',io.BASE+'/run'));print('E1017 full fixed-cohort replication audit ended; no raw source content displayed.')
