"""Source-free numerical grid; generated arrays only, no manuscript content."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,math
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.bidirectional_ctc32 import initialize_bidirectional32,forward_bidirectional32,backward_bidirectional32,objective_bidirectional32,KEYS
from src.imaging.ctc_numpy import loss_gradient
from src.imaging.nonlinear_ctc import JointAdam
from src.imaging.native_checkpoint_io import native_verified_npz
O=Path('results/E176/v2');r=load('data/metadata/E176_preregistration.json');amendment=load('data/metadata/E176_execution_amendment_v2.json');assert sha(__file__)==amendment['driver_sha256'];assert not (O/'cases.json').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
O.mkdir();(O/'arrays').mkdir();started=time.perf_counter();records=[];source_records=[];epsilon=1e-5;index=0
for D,H,T in r['grid']:
 for seed in r['seeds']:
  source_id=len(source_records);X=np.random.default_rng(seed).normal(0,.2,(T,D));X[:,-1]=1;P=initialize_bidirectional32(D,H,seed+1000);source_path=O/'arrays'/f'source_{source_id:03d}.npz';native_verified_npz(source_path,dict(X=X,**P));source_records.append(dict(source_id=source_id,D=D,H=H,T=T,seed=seed,path=source_path.as_posix(),sha256=sha(source_path)));targets=[[],[30]]+([[31,31],[30,31,30]] if T>=3 else [])
  for target in targets:
   index=len(records);loss,G=objective_bidirectional32(X,P,target);logits,cache=forward_bidirectional32(X,P);raw,dg=loss_gradient(logits,target);factor=4/T if not target else 1/len(target);ignored,dx=backward_bidirectional32(dg*factor,cache,P);rng=np.random.default_rng(1764000+index);directions={k:rng.normal(size=P[k].shape) for k in KEYS};norm=math.sqrt(sum(float((z*z).sum()) for z in directions.values()));directions={k:z/norm for k,z in directions.items()};parameter_analytic=sum(float((G[k]*directions[k]).sum()) for k in KEYS);parameter_numeric=(objective_bidirectional32(X,{k:P[k]+epsilon*directions[k] for k in KEYS},target)[0]-objective_bidirectional32(X,{k:P[k]-epsilon*directions[k] for k in KEYS},target)[0])/(2*epsilon);input_direction=rng.normal(size=X.shape);input_direction[:,-1]=0;input_direction/=np.linalg.norm(input_direction);input_analytic=float((dx*input_direction).sum());input_numeric=(objective_bidirectional32(X+epsilon*input_direction,P,target)[0]-objective_bidirectional32(X-epsilon*input_direction,P,target)[0])/(2*epsilon);error=max(abs(parameter_analytic-parameter_numeric)/max(1,abs(parameter_analytic),abs(parameter_numeric)),abs(input_analytic-input_numeric)/max(1,abs(input_analytic),abs(input_numeric)));path=O/'arrays'/f'case_{index:03d}.npz';native_verified_npz(path,dict(logits=logits,input_gradient=dx,input_direction=input_direction,**{'gradient_'+k:G[k] for k in KEYS},**{'direction_'+k:directions[k] for k in KEYS}));records.append(dict(case=index,source_id=source_id,target=target,normalized_objective=loss,parameter_direction_analytic=parameter_analytic,parameter_direction_numeric=parameter_numeric,input_direction_analytic=input_analytic,input_direction_numeric=input_numeric,maximum_normalized_direction_error=error,path=path.as_posix(),sha256=sha(path)));dump(O/'progress.json',dict(completed_cases=len(records),total=78,maximum_normalized_direction_error=max(z['maximum_normalized_direction_error'] for z in records),seconds=time.perf_counter()-started));assert error<=1e-6
  print(dict(source=source_id,T=T,cases=len(records),seconds=time.perf_counter()-started),flush=True)
assert len(source_records)==21 and len(records)==78;dump(O/'sources.json',source_records);dump(O/'cases.json',records);timings=[]
for D,H in ((41,24),(81,18)):
 for T in (16,128,512):
  rng=np.random.default_rng(1769000+D+T);X=rng.normal(0,.2,(T,D));X[:,-1]=1;P=initialize_bidirectional32(D,H,1768000+D+T);initial={k:v.copy() for k,v in P.items()};opt=JointAdam(P);target=[30,31,30];elapsed=[]
  for step in range(8):
   begin=time.perf_counter();value,G=objective_bidirectional32(X,P,target if step%2==0 else []);opt.update(P,G);duration=time.perf_counter()-begin
   if step>=3:elapsed.append(duration)
  path=O/'arrays'/f'timing_D{D}_T{T}.npz';native_verified_npz(path,dict(X=X,steps=np.asarray(opt.steps,dtype=np.int64),**{'initial_'+k:v for k,v in initial.items()},**P,**{'m_'+k:opt.m[k] for k in KEYS},**{'v_'+k:opt.v[k] for k in KEYS}));saved=np.load(path);Q={k:saved[k].copy() for k in KEYS};other=JointAdam(Q);other.steps=int(saved['steps']);other.m={k:saved['m_'+k].copy() for k in KEYS};other.v={k:saved['v_'+k].copy() for k in KEYS};opt.update(P,objective_bidirectional32(X,P,target)[1]);other.update(Q,objective_bidirectional32(X,Q,target)[1]);assert opt.steps==other.steps==9
  for k in KEYS:assert np.array_equal(P[k],Q[k]) and np.array_equal(opt.m[k],other.m[k]) and np.array_equal(opt.v[k],other.v[k])
  continuation=O/'arrays'/f'timing_D{D}_T{T}_continued.npz';native_verified_npz(continuation,dict(steps=np.asarray(opt.steps,dtype=np.int64),**P,**{'m_'+k:opt.m[k] for k in KEYS},**{'v_'+k:opt.v[k] for k in KEYS}));timings.append(dict(D=D,H=H,T=T,warmups=3,measured_updates=5,seconds_per_update=elapsed,mean_seconds_per_update=float(np.mean(elapsed)),maximum_seconds_per_update=max(elapsed),state_path=path.as_posix(),state_sha256=sha(path),continuation_path=continuation.as_posix(),continuation_sha256=sha(continuation),full_Adam_resume_exact=True))
dump(O/'timing.json',timings);dump(O/'summary.json',dict(source_free=True,input_initializations=21,objective_cases=78,directional_checks=156,maximum_normalized_direction_error=max(z['maximum_normalized_direction_error'] for z in records),timing_conditions=6,full_Adam_resume_exact=True,manuscript_data_read=False,manuscript_models_trained=0,numerical_prediction_pass=True));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(load(O/'summary.json'),flush=True)
