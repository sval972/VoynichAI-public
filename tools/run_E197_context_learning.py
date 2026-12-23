"""E197 fixed same-parameter context by geometry training, GPU pixels/CPU CTC."""
from pathlib import Path
import sys,time,json,gzip
sys.path.insert(0,str(Path.cwd()))
from tools.E189_pixel_runtime_helpers import configure
import numpy as np,torch
from tools.run_positional_inventory import load,dump,sha
from tools.E197_context_learning_helpers import ARMS,dataset,input_tensor,models,checkpoint_arrays,order,optimizer
from src.imaging.local_pixel_reader import update
from src.imaging.native_checkpoint_io import native_verified_npz
from src.imaging.ctc_numpy import greedy_decode,edit_distance,loss_gradient
O=Path('results/E197/v1');r=load('data/metadata/E197_preregistration.json');assert not (O/'summary.json').exists() and sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
assert torch.__version__=='2.6.0+cu124' and torch.cuda.is_available();configure(torch);rows=dataset();assert len(rows)==202;byid={z['id']:z for z in rows};metadata=[{k:v for k,v in z.items() if k not in ('raster','X')} for z in rows];data={}
for z in rows:data[z['id']+'_raster']=z['raster'];data[z['id']+'_X']=z['X']
native_verified_npz(O/'generated_rows.npz',data);dump(O/'generated_rows.json',metadata);inputs={(kind,z['id']):input_tensor(kind,z) for kind in ('near','wide') for z in rows};M=models();A={arm:optimizer(model.parameters()) for arm,model in M.items()};start=time.perf_counter();native_verified_npz(O/'checkpoints/round_000.npz',checkpoint_arrays(M,A));orders=[];n=0
with (O/'updates.jsonl.gz').open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as f:
 for n in range(1,301):
  indices=order(n);orders.append(indices);losses={arm:0. for arm in ARMS}
  for i in indices:
   for arm,(kind,geometry) in ARMS.items():
    real=byid[f'FIT_variable_{i:03d}' if geometry=='mixed' and n%2==0 else f'FIT_{i:03d}'];blank=byid[f"EMPTY_white_{len(real['X']):03d}"]
    for row in (real,blank):
     loss,norm=update(M[arm],A[arm],inputs[kind,row['id']],row['target']);losses[arm]+=loss;steps=int(next(iter(A[arm].state.values()))['step']);f.write((json.dumps(dict(round=n,index=i,arm=arm,row=row['id'],step=steps,loss=loss,unclipped_gradient_norm=norm),separators=(',',':'))+'\n').encode())
  if n%20==0:
   f.flush();native_verified_npz(O/f'checkpoints/round_{n:03d}.npz',checkpoint_arrays(M,A));dump(O/'progress.json',dict(round=n,updates_per_arm=n*48,mean_training_loss={arm:v/48 for arm,v in losses.items()},seconds=time.perf_counter()-start));print(load(O/'progress.json'),flush=True)
  if time.perf_counter()-start>=1800 and n<300:
   if n%20:native_verified_npz(O/f'checkpoints/round_{n:03d}.npz',checkpoint_arrays(M,A))
   break
dump(O/'train_orders.json',orders)
if n<300:dump(O/'incomplete.json',dict(reason='fixed_operational_cap1800seconds',rounds=n,updates_per_arm=n*48,endpoint_not_evaluated=True,checkpoint_preserved=True));sys.exit(2)
outputs=[];emissions={};metrics={}
for arm,(kind,_) in ARMS.items():
 groups={}
 with torch.no_grad():
  for row in rows:
   a=M[arm](inputs[kind,row['id']]).detach().cpu().double().numpy();emissions[arm+'_'+row['id']]=a;pred=greedy_decode(a);target=row['target'];record=dict(arm=arm,id=row['id'],role=row['role'],target=target,predicted=pred,edit_errors=edit_distance(target,pred),exact=target==pred,reference_CTC_loss=loss_gradient(a,target)[0],selected_log_probability=-loss_gradient(a,pred)[0]);outputs.append(record);groups.setdefault(row['role'],[]).append(record)
 m={}
 for role,values in groups.items():
  labels=sum(len(z['target']) for z in values);errors=sum(z['edit_errors'] for z in values);m[role]=dict(lines=len(values),reference_labels=labels,edit_errors=errors,CER=errors/labels if labels else None,exact_lines=sum(z['exact'] for z in values),empty_decodes=sum(not z['predicted'] for z in values))
 metrics[arm]=m
predictions={}
for kind in ('near','wide'):
 wide=metrics[kind+'_wide'];mixed=metrics[kind+'_mixed'];predictions[kind]=dict(mixed_FIT_wide_exact=mixed['FIT']['exact_lines']==24,mixed_FIT_variable_exact=mixed['FIT_variable']['exact_lines']==24,mixed_wide_probe_CER=mixed['PROBE_wide']['edit_errors']<=9,mixed_variable_probe_CER=mixed['PROBE_variable']['edit_errors']<=9,mixed_white_empty=mixed['EMPTY_white']['empty_decodes']==13,augmentation_reduces_variable_errors_at_least10=wide['PROBE_variable']['edit_errors']-mixed['PROBE_variable']['edit_errors']>=10);predictions[kind]['mixed_joint_readiness']=all(v for k,v in predictions[kind].items() if k!='augmentation_reduces_variable_errors_at_least10')
native_verified_npz(O/'endpoint_emissions.npz',emissions);dump(O/'endpoint_outputs.json',outputs);dump(O/'summary.json',dict(arms=metrics,predictions=predictions,context_parameter_count=7696,near_span=7,wide_span=15,initial_seed=190003,primary_both_mixed_joint=all(z['mixed_joint_readiness'] for z in predictions.values()),secondary_both_augmentation_improvement=all(z['augmentation_reduces_variable_errors_at_least10'] for z in predictions.values()),rounds=300,updates_per_arm=14400,total_updates=57600,source_free_only=True,reused_adaptive_probe_contract=True,CPU_CTC_only=True,GPU_float32_operations=True,no_historical_native_CAL_FINAL_exposure=True));dump(O/'execution.json',dict(seconds=time.perf_counter()-start,CUDA_peak_allocated_bytes=torch.cuda.max_memory_allocated(),artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),device=torch.cuda.get_device_name(0),torch_version=torch.__version__));print(load(O/'summary.json'),flush=True)
