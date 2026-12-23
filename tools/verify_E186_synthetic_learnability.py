"""Independent E186 feature, full update, checkpoint and graph audit."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import sys,time,json,gzip,itertools,subprocess
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.E186_synthetic_reference import scalar_features,replay,ReplayAdam
from tools.source2_verification_helpers import graph_probability,distance,greedy
from tools.E186_synthetic_helpers import initialize
O=Path('results/E186/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E186_preregistration.json')
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest','tests.test_fixed_rate_adam','tests.test_synthetic_symbol_lines','tests.test_bidirectional_ctc32','tests.test_recurrent_numerical_audit','tests.test_E186_synthetic_contract'],capture_output=True,text=True);assert q.returncode==0 and 'Ran 31 tests' in q.stderr;prior=prior_checks();rows=load(O/'generated_rows.json');stored=np.load(O/'generated_rows.npz',allow_pickle=False);fit=[(k,) for k in (2,3,4,5)]+list(itertools.product((2,3,4,5),repeat=2))+[(2,3,4,5),(3,4,5,2),(4,5,2,3),(5,2,3,4)];probe=list(itertools.product((2,3,4,5),repeat=3));expected=[]
for role,targets in [('FIT',fit),('PROBE_wide',probe),('PROBE_variable',probe)]:
 for i,target in enumerate(targets):
  frames=[0]
  for j,k in enumerate(target):
   frames.extend([k]*(1+(k+j)%4 if role=='PROBE_variable' else 3))
   if role!='PROBE_variable' or j+1<len(target) and target[j+1]==k:frames.append(0)
  frames.append(0);a=np.full((32,len(frames)*2),255,dtype=np.uint8)
  for t,k in enumerate(frames):
   if k:a[(k-2)*8:(k-1)*8,t*2:t*2+2]=95
  expected.append(dict(id=f'{role}_{i:03d}',role=role,target=list(target),frames=frames,raster=a[:,::-1].copy()))
for T in sorted({len(z['frames']) for z in expected}):
 for kind in ('white','noise8'):
  a=np.full((32,2*T),255,dtype=np.uint8) if kind=='white' else np.clip(255-np.random.default_rng(186100+T).normal(0,8,(32,2*T)),0,255).astype(np.uint8);expected.append(dict(id=f'EMPTY_{kind}_{T:03d}',role='EMPTY_'+kind,target=[],frames=[],raster=a))
assert len(expected)==len(rows);data={}
for z,a in zip(rows,expected):
 assert z=={k:v for k,v in a.items() if k!='raster'};np.testing.assert_array_equal(stored[z['id']+'_raster'],a['raster']);X=stored[z['id']+'_X'];np.testing.assert_allclose(X,scalar_features(a['raster']),rtol=0,atol=2e-16);data[z['id']]={**z,'X':X}
assert set(stored.files)=={z['id']+suffix for z in rows for suffix in ('_X','_raster')};stored.close();arms={'recurrent_010':('recurrent',.01),'recurrent_001':('recurrent',.001),'local_010':('local',.01),'local_001':('local',.001)};P={a:initialize(arch) for a,(arch,_) in arms.items()};A={a:ReplayAdam(P[a],rate) for a,(_,rate) in arms.items()};start=time.perf_counter();checkpoints=0

def check(n):
 global checkpoints
 with np.load(O/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as c:
  keys=set()
  for arm in arms:
   for k in P[arm]:
    for label,d in [('P',P[arm]),('m',A[arm].m),('v',A[arm].v)]:key=arm+'_'+label+'_'+k;keys.add(key);np.testing.assert_array_equal(c[key],d[k])
   key=arm+'_steps';keys.add(key);assert int(c[key])==A[arm].steps
  assert set(c.files)==keys
 checkpoints+=1
check(0);orders=load(O/'train_orders.json');updates=0
with gzip.open(O/'updates.jsonl.gz','rt',encoding='utf-8') as f:
 for n in range(1,301):
  indices=np.random.default_rng(186003+n).permutation(24).tolist();assert orders[n-1]==indices
  for i in indices:
   real=data[f'FIT_{i:03d}'];blank=data[f"EMPTY_white_{len(real['X']):03d}"]
   for row in (real,blank):
    for arm,(arch,_) in arms.items():
     record=json.loads(next(f));loss,G,_=replay(arch,row['X'],P[arm],row['target']);norm=A[arm].update(P[arm],G);assert record==dict(round=n,index=i,row=row['id'],arm=arm,step=A[arm].steps,loss=loss,unclipped_gradient_norm=norm);updates+=1
  if n%20==0:check(n);print(dict(round=n,updates=updates,checkpoints=checkpoints,seconds=time.perf_counter()-start),flush=True)
 assert f.read()==''
outputs=load(O/'endpoint_outputs.json');assert len(outputs)==len(rows)*4;summary=load(O/'summary.json');maxdiff=0.;graphs=0;metrics={};predictions={}
for arm,(arch,_) in arms.items():
 groups={}
 for row in rows:
  rec=outputs.pop(0);z=data[row['id']];_,_,logits=replay(arch,z['X'],P[arm],z['target']);pred=greedy(logits);ref=-graph_probability(logits,z['target']);selected=graph_probability(logits,pred);graphs+=2;diff=max(abs(ref-rec['reference_CTC_loss']),abs(selected-rec['selected_log_probability']));maxdiff=max(maxdiff,diff);assert diff<=1e-10;assert rec['arm']==arm and rec['id']==row['id'] and rec['role']==row['role'] and rec['target']==row['target'] and rec['predicted']==pred and rec['edit_errors']==distance(row['target'],pred) and rec['exact']==(pred==row['target']);groups.setdefault(row['role'],[]).append(rec)
 m={}
 for role,values in groups.items():
  labels=sum(len(z['target']) for z in values);errors=sum(z['edit_errors'] for z in values);m[role]=dict(lines=len(values),reference_labels=labels,edit_errors=errors,CER=errors/labels if labels else None,exact_lines=sum(z['exact'] for z in values),empty_decodes=sum(not z['predicted'] for z in values))
 metrics[arm]=m;predictions[arm]=dict(FIT_exact=m['FIT']['exact_lines']==24,wide_probe_CER=m['PROBE_wide']['CER']<=.05,white_empty=m['EMPTY_white']['empty_decodes']==m['EMPTY_white']['lines']);predictions[arm]['joint']=all(predictions[arm].values())
assert summary==dict(arms=metrics,predictions=predictions,at_least_one_joint=any(z['joint'] for z in predictions.values()),rounds=300,updates_per_arm=14400,source_free_only=True,no_language_mapping=True,no_historical_CAL_native_exposure=True)
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=31,generated_rows=len(rows),feature_matrices_verified=len(rows),updates_bit_exact=updates,checkpoints_bit_exact=checkpoints,independent_graph_probabilities=graphs,maximum_graph_difference=maxdiff,prior_unique_hash_checks=len(prior),source_free_only=True,seconds=time.perf_counter()-start));print(load(O/'validation.json'))
