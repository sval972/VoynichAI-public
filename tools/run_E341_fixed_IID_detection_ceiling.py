from pathlib import Path
from fractions import Fraction as F
from itertools import product
import sys,time,platform,unittest
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E269_control_spec import encode
from tools.E282_process_memory import memory
from tools.E341_detection_ceiling_spec import *
from src.statistics.iid_detection_ceiling import iid_power_ceiling
T=time.perf_counter();reg=load('data/metadata/E341_preregistration.json')
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h,p
assert platform.python_version()==reg['python'];R=Path('results/E341/v1');assert not R.exists();R.mkdir(parents=True)
test=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName('tests.test_E341_iid_detection_ceiling'));assert test.wasSuccessful() and test.testsRun==8;dump(R/'fixtures.json',dict(tests=8,failures=0,errors=0,pass_=True));toy_nodes=[];toy_rows=[];event_rows=[]
for ti,(p,q,max_n,event_n) in enumerate(TOYS):
 for n in range(max_n+1):
  leaves=[]
  for seq in product(range(len(p)),repeat=n):
   P=Q=F(1)
   for i in seq:P*=p[i];Q*=q[i]
   row=dict(toy=ti,n=n,sequence=seq,null=P,true=Q);leaves.append(row);toy_nodes.append(row)
  assert sum(r['null'] for r in leaves)==sum(r['true'] for r in leaves)==1
  delta=sum(((r['true']-r['null'])**2/r['null'] for r in leaves),F());tv=sum((abs(r['true']-r['null']) for r in leaves),F())/2
  ceilings=[]
  for alpha in ALPHAS:
   ceiling=iid_power_ceiling(q,p,n,alpha,SCALE);assert ceiling['product_chi_square']==delta and tv<=ceiling['total_variation_upper'];ceilings.append(ceiling)
   if n<=event_n:
    for mask in range(1<<len(leaves)):
     event=[r for i,r in enumerate(leaves) if mask&(1<<i)];P=sum((r['null'] for r in event),F());Q=sum((r['true'] for r in event),F());admissible=P<=alpha
     if admissible:assert Q<=ceiling['refusal_power_upper']
     event_rows.append(dict(toy=ti,n=n,alpha=alpha,event_mask=mask,null_event_probability=P,true_event_probability=Q,admissible_size=admissible,power_upper=ceiling['refusal_power_upper']))
  toy_rows.append(dict(toy=ti,n=n,nodes=len(leaves),null_total=F(1),true_total=F(1),direct_product_chi_square=delta,direct_total_variation=tv,ceilings=ceilings))
assert (len(toy_nodes),len(toy_rows),len(event_rows))==(247,17,2156);savegz(R/'toy_nodes.jsonl.gz',encode(toy_nodes));savegz(R/'toy_rows.jsonl.gz',encode(toy_rows));savegz(R/'toy_event_rows.jsonl.gz',encode(event_rows))
null=readgz(Path('results/E324/v1/candidate_profiles.jsonl.gz'));outside=readgz(Path('results/E334/v1/outside_profiles.jsonl.gz'));records=[]
for ki in range(24):
 p=null[ki];q=outside[ki];assert p['source']==0 and p['key_index']==q['key_index']==ki and q['kind']=='close_channel' and p['literal_map']==q['literal_map'] and p['word_counts']==q['word_counts'] and q['epsilon']==[9,40]
 P=tuple(F(*v) for v in p['conditional']);Q=tuple(F(*v) for v in q['conditional']);assert len(P)==len(Q)==21
 for n in SIZES:records.append(dict(key_index=ki,null_profile_index=p['index'],outside_profile_index=q['index'],null_conditional=P,true_conditional=Q,ceiling=iid_power_ceiling(Q,P,n,F(1,20),SCALE)))
 dump(R/'progress.json',dict(profiles=ki+1,records=len(records),seconds=time.perf_counter()-T));assert time.perf_counter()-T<=300
savegz(R/'profile_ceilings.jsonl.gz',encode(records));elapsed=time.perf_counter()-T;mem=memory();dump(R/'producer_summary.json',dict(status='complete_ungraded',profiles=24,records=120,toy_nodes=247,toy_moments=17,toy_event_comparisons=2156,scientific_fixtures=8,seconds=elapsed,memory=mem,operational=elapsed<=300 and mem['peak_working_set_bytes']<2**30,no_draws_or_native_calibration=True,registration_sha256=sha('data/metadata/E341_preregistration.json')))
print('E341 exact IID ceiling records saved; no new sampling')
