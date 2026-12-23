from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,local,now
from tools.E900_supervisor import run
import tools.E900_check as check
B='results/E900/v1';Q=B+'/qualification/controller_v1';local(Q).mkdir(parents=True,exist_ok=False);cases=[]
for mode,timeout in [('PASS',10),('FAIL',10),('TIMEOUT',.05)]:
 r=run(sys.executable,'tools/E900_controller_fixture_child.py',[mode],Q+'/'+mode,timeout);assert r['ended']and r['pid']is not None
 if mode=='PASS':assert r['returncode']==0 and not r['timed_out']
 if mode=='FAIL':assert r['returncode']==3 and not r['timed_out']
 if mode=='TIMEOUT':assert r['timed_out']and r['returncode']not in [0,None]
 cases.append(dict(mode=mode,ended=r['ended'],timed_out=r['timed_out'],returncode=r['returncode']))
original=check.BASE;check.BASE=Q
try:
 write(Q+'/pipeline_receipt.json',dict(all_owned_children_ended=True,workers=[]));v=check.evaluate(read('data/metadata/E900_preregistration.json'));assert v['P0']=='PARTIAL_REQUIRED_REPLAY_STAGE_OR_DEADLINE'and v['prediction_all16_vectors_bitwise_identical']is None and len(v['original_missing_paths'])==2
finally:check.BASE=original
assert not local(B+'/run').exists()and not local(B+'/tickets').exists()and not local('cache/E900').exists()
write(B+'/qualification_controller.json',dict(utc=now(),status='PASS',owned_cases=cases,missing_required_receipt_is_partial_unassessed=True,no_original_scope_paths_created=True,all_owned_children_ended=True,actual_weight_or_model_or_source_feature_reads=0))
print('E900 owned controller PASS: normal exit, failure, kill-and-reap, missing receipt preserved as partial')
