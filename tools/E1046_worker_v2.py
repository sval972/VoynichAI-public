from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1046_io_v2 as io,E1046_data_v2 as data
from tools.E1039_writer import Writer
def run(role,config,dest,owned=False):
 c=io.read(config);p=c['problem'];fault=c.get('faults',{}).get(role)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC))and config==io.BASE+'/actual_config.json'and dest==io.BASE+'/run/'+role+'.json'
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 io.validate(p,owned);from importlib import import_module
 model=import_module('tools.E1046_partition_'+role);status='COMPLETE';error=None;summary=parts=None;descriptors={};evaluated=0
 try:
  records,summary=data.load(p,role)
  if summary['logical_memberships']>p['logical_membership_cap']:status='CENSORED_LOGICAL_MEMBERSHIPS'
  else:
   groups={name:model.groups(records,name)for name in p['partitions']};assert all(len(g['observed_prediction_values'])==1 for g in groups['PLANE_WRITER']);parts={name:model.statistics(gs,summary)for name,gs in groups.items()};assert parts['PLANE_WRITER']['oracle_correct_ceiling']>=parts['PLANE']['oracle_correct_ceiling']and summary['original_recorded_correct']<=parts['PLANE_WRITER']['oracle_correct_ceiling']
   for partition,gs in groups.items():
    path=dest[:-5]+'_'+partition+'.jsonl.gz';w=Writer(path,p);receipt=None
    try:
     for g in gs:
      if fault=='bad_member'and partition=='PLANE'and g['ordinal']==0:g=dict(g,members=g['members']+[g['members'][0]])
      w.add(g);evaluated+=1
    finally:receipt=w.receipt()
    rp=dest[:-5]+'_'+partition+'_receipt.json';io.write(rp,receipt);descriptors[partition]=dict(path=path,receipt=rp,path_SHA256=io.sha(path),receipt_SHA256=io.sha(rp))
    if receipt['status']!='COMPLETE':raise ValueError('incomplete_group_ledger')
 except Exception as e:status='CONTRACT_REFUSAL';error=dict(type=type(e).__name__,condition=str(e));parts=None
 try:io.after(p);unchanged=True
 except Exception:unchanged=False
 projection=None if status=='CONTRACT_REFUSAL'else data.projection(summary,parts)
 if fault=='disagreement'and projection is not None:projection=dict(projection,primary='OWNED_FAULT')
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,partitions=descriptors,groups_evaluated=evaluated,inputs_identity_after=unchanged,private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
