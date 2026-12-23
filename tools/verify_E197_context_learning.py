"""E197 independent raster and functional GPU full trajectory audit."""
from pathlib import Path
import sys,time,json,gzip,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from tools.run_positional_inventory import load,dump,sha,prior_checks
from src.imaging.context_pixel_replay import replay_context_update,seed_parameters
from src.imaging.context_pixel_reader import functional_context
from tools.E186_synthetic_reference import scalar_features
from tools.source2_verification_helpers import graph_probability,greedy,distance
O=Path('results/E197/v1');assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists();r=load('data/metadata/E197_preregistration.json')
assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 41 tests' in q.stderr;prior=prior_checks();configure(torch);assert torch.__version__=='2.6.0+cu124';metadata=load(O/'generated_rows.json');old=load('results/E186/v1/generated_rows.json');data=np.load(O/'generated_rows.npz',allow_pickle=False);original=np.load('results/E186/v1/generated_rows.npz',allow_pickle=False);expected=[];rasters={}
for z in old:
 expected.append({**z,'source_origin':'sealed_E186_generated_contract'});rasters[z['id']]=original[z['id']+'_raster'];np.testing.assert_array_equal(data[z['id']+'_X'],original[z['id']+'_X']);np.testing.assert_array_equal(data[z['id']+'_raster'],original[z['id']+'_raster'])
for i,z in enumerate(old[:24]):
 target=z['target'];frames=[0]
 for j,k in enumerate(target):
  frames.extend([k]*(1+(k+j)%4))
  if j+1<len(target) and target[j+1]==k:frames.append(0)
 frames.append(0);reading=np.full((32,2*len(frames)),255,dtype=np.uint8)
 for t,k in enumerate(frames):
  if k:reading[(k-2)*8:(k-1)*8,t*2:t*2+2]=95
 id=f'FIT_variable_{i:03d}';rasters[id]=reading[:,::-1].copy();expected.append(dict(id=id,role='FIT_variable',target=target,frames=frames,source_origin='new_variable_FIT_geometry'))
oldwidths={original[z['id']+'_X'].shape[0] for z in old if z['role']=='EMPTY_white'};allwidths={a.shape[1]//2 for a in rasters.values()}
for T in sorted(allwidths-oldwidths):
 for kind in ('white','noise8'):
  id=f'EMPTY_{kind}_{T:03d}';rasters[id]=np.full((32,2*T),255,dtype=np.uint8) if kind=='white' else np.clip(255-np.random.default_rng(186100+T).normal(0,8,(32,2*T)),0,255).astype(np.uint8);expected.append(dict(id=id,role='EMPTY_'+kind,target=[],frames=[],source_origin='new_matched_width_empty'))
assert metadata==expected and len(metadata)==202;assert set(data.files)=={z['id']+suffix for z in metadata for suffix in ('_raster','_X')};rows={};inputs={}
for z in metadata:
 id=z['id'];a=rasters[id];np.testing.assert_array_equal(data[id+'_raster'],a);X=data[id+'_X'].copy(order='K');np.testing.assert_allclose(X,scalar_features(a),atol=2e-16,rtol=0);rows[id]={**z,'X':X};pix=((1-a[:,::-1].astype(np.float64)/255)[None,None]).copy();inputs['near',id]=torch.tensor(pix,dtype=torch.float32,device='cuda');inputs['wide',id]=inputs['near',id]
data.close();original.close();arms={'near_wide':('near','wide'),'near_mixed':('near','mixed'),'wide_wide':('wide','wide'),'wide_mixed':('wide','mixed')};P={};A={}
for arm,(kind,_) in arms.items():
 P[arm]={k:torch.nn.Parameter(torch.tensor(v,dtype=torch.float32,device='cuda')) for k,v in seed_parameters(190003).items()};A[arm]=torch.optim.Adam(P[arm].values(),lr=.001,betas=(.9,.999),eps=1e-8,foreach=False,fused=False,amsgrad=False)
checks=0;updates=0;start=time.perf_counter()
def check(n):
 global checks
 with np.load(O/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as saved:
  keys=set()
  for arm in arms:
   for name,p in P[arm].items():
    prefix=arm+'_'+name.replace('.','_');state=A[arm].state.get(p,{});arrays={'P':p.detach().cpu().numpy(),'m':state['exp_avg'].detach().cpu().numpy() if state else np.zeros_like(p.detach().cpu().numpy()),'v':state['exp_avg_sq'].detach().cpu().numpy() if state else np.zeros_like(p.detach().cpu().numpy()),'steps':np.array(int(state['step']) if state else 0,dtype=np.int64)}
    for suffix,a in arrays.items():key=prefix+'_'+suffix;keys.add(key);np.testing.assert_array_equal(saved[key],a)
  assert set(saved.files)==keys
 checks+=1
check(0);orders=load(O/'train_orders.json');assert len(orders)==300
with gzip.open(O/'updates.jsonl.gz','rt',encoding='utf-8') as f:
 for n in range(1,301):
  indices=np.random.default_rng(186003+n).permutation(24).tolist();assert orders[n-1]==indices
  for i in indices:
   for arm,(kind,geometry) in arms.items():
    real=rows[f'FIT_variable_{i:03d}' if geometry=='mixed' and n%2==0 else f'FIT_{i:03d}'];blank=rows[f"EMPTY_white_{len(real['X']):03d}"]
    for row in (real,blank):
     record=json.loads(next(f));loss,norm=replay_context_update(kind,inputs[kind,row['id']],P[arm],A[arm],row['target']);steps=int(next(iter(A[arm].state.values()))['step']);assert record==dict(round=n,index=i,arm=arm,row=row['id'],step=steps,loss=loss,unclipped_gradient_norm=norm);updates+=1
  if n%20==0:check(n);print(dict(round=n,updates=updates,checkpoints=checks,seconds=time.perf_counter()-start),flush=True)
 assert f.read()==''
outputs=load(O/'endpoint_outputs.json');emissions=np.load(O/'endpoint_emissions.npz',allow_pickle=False);summary=load(O/'summary.json');assert len(outputs)==808;keys=set();metrics={};maxgraph=0.;graphs=0
for arm,(kind,_) in arms.items():
 groups={}
 for z in metadata:
  id=z['id'];rec=outputs.pop(0);key=arm+'_'+id;keys.add(key)
  with torch.no_grad():a=functional_context(kind,inputs[kind,id],P[arm]).detach().cpu().double().numpy()
  np.testing.assert_array_equal(a,emissions[key]);pred=greedy(a);target=z['target'];ref=-graph_probability(a,target);selected=graph_probability(a,pred);difference=max(abs(ref-rec['reference_CTC_loss']),abs(selected-rec['selected_log_probability']));assert difference<=1e-10;maxgraph=max(maxgraph,difference);graphs+=2;assert rec['arm']==arm and rec['id']==id and rec['role']==z['role'] and rec['target']==target and rec['predicted']==pred and rec['edit_errors']==distance(target,pred) and rec['exact']==(target==pred);groups.setdefault(z['role'],[]).append(rec)
 m={}
 for role,values in groups.items():
  labels=sum(len(z['target']) for z in values);errors=sum(z['edit_errors'] for z in values);m[role]=dict(lines=len(values),reference_labels=labels,edit_errors=errors,CER=errors/labels if labels else None,exact_lines=sum(z['exact'] for z in values),empty_decodes=sum(not z['predicted'] for z in values))
 metrics[arm]=m
assert set(emissions.files)==keys;emissions.close();predictions={}
for kind in ('near','wide'):
 wide=metrics[kind+'_wide'];mixed=metrics[kind+'_mixed'];predictions[kind]=dict(mixed_FIT_wide_exact=mixed['FIT']['exact_lines']==24,mixed_FIT_variable_exact=mixed['FIT_variable']['exact_lines']==24,mixed_wide_probe_CER=mixed['PROBE_wide']['edit_errors']<=9,mixed_variable_probe_CER=mixed['PROBE_variable']['edit_errors']<=9,mixed_white_empty=mixed['EMPTY_white']['empty_decodes']==13,augmentation_reduces_variable_errors_at_least10=wide['PROBE_variable']['edit_errors']-mixed['PROBE_variable']['edit_errors']>=10);predictions[kind]['mixed_joint_readiness']=all(v for k,v in predictions[kind].items() if k!='augmentation_reduces_variable_errors_at_least10')
assert summary==dict(arms=metrics,predictions=predictions,context_parameter_count=7696,near_span=7,wide_span=15,initial_seed=190003,primary_both_mixed_joint=all(z['mixed_joint_readiness'] for z in predictions.values()),secondary_both_augmentation_improvement=all(z['augmentation_reduces_variable_errors_at_least10'] for z in predictions.values()),rounds=300,updates_per_arm=14400,total_updates=57600,source_free_only=True,reused_adaptive_probe_contract=True,CPU_CTC_only=True,GPU_float32_operations=True,no_historical_native_CAL_FINAL_exposure=True);assert updates==57600 and checks==16
oldO=Path('results/E190/v1');baseline_updates=0;new_updates=[]
with gzip.open(O/'updates.jsonl.gz','rt',encoding='utf8') as f:new_updates=[json.loads(line) for line in f]
with gzip.open(oldO/'updates.jsonl.gz','rt',encoding='utf8') as f:
 old_updates=[json.loads(line) for line in f if json.loads(line)['arm'].startswith('pixel_')]
near_updates=[z for z in new_updates if z['arm'].startswith('near_')]
assert len(near_updates)==len(old_updates)==28800
for a,b in zip(near_updates,old_updates):
 b={**b,'arm':b['arm'].replace('pixel_','near_',1)};assert a==b;baseline_updates+=1
for n in range(0,301,20):
 with np.load(O/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as a,np.load(oldO/f'checkpoints/round_{n:03d}.npz',allow_pickle=False) as b:
  for key in a.files:
   if key.startswith('near_'):np.testing.assert_array_equal(a[key],b[key.replace('near_','pixel_',1)])
with np.load(O/'endpoint_emissions.npz',allow_pickle=False) as a,np.load(oldO/'endpoint_emissions.npz',allow_pickle=False) as b:
 for key in a.files:
  if key.startswith('near_'):np.testing.assert_array_equal(a[key],b[key.replace('near_','pixel_',1)])
dump(O/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),fixture_tests=41,source_free_generated_rows=202,bit_exact_training_updates=updates,bit_exact_full_checkpoints=checks,bit_exact_endpoint_emissions=808,independent_graph_probabilities=graphs,maximum_graph_difference=maxgraph,prior_unique_hash_checks=len(prior),GPU_float32_CPU_CTC_contract=True,replay_uses_shared_Torch_primitives=True,source_free_only=True,inherited_order_preserving_array_contract=True,independent_seed_generation=True,bit_exact_E190_near_reproduction_updates=baseline_updates,bit_exact_E190_near_reproduction_states=16,bit_exact_E190_near_reproduction_emissions=404,seconds=time.perf_counter()-start));print(load(O/'validation.json'))
