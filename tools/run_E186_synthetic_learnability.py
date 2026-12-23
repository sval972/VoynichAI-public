"""E186 fixed source-free learning; no historical pixels/text, CAL or native corpus."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import sys,time,json,gzip
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E186_synthetic_helpers import ARMS,ROUNDS,dataset,order,initialize,objective,logits,arrays,FixedRateAdam
from src.imaging.native_checkpoint_io import native_verified_npz
from src.imaging.ctc_numpy import greedy_decode,edit_distance,loss_gradient
O=Path('results/E186/v1');r=load('data/metadata/E186_preregistration.json');assert sha(r['protocol'])==r['sha256'] and not (O/'summary.json').exists()
for p,h in {**r['code'],**r['inputs']}.items():assert sha(p)==h,p
rows=dataset();snapshot={};metadata=[]
for z in rows:snapshot[z['id']+'_raster']=z['raster'];snapshot[z['id']+'_X']=z['X'];metadata.append({k:v for k,v in z.items() if k not in ('raster','X')})
native_verified_npz(O/'generated_rows.npz',snapshot);dump(O/'generated_rows.json',metadata);fit=[z for z in rows if z['role']=='FIT'];empty={len(z['X']):z for z in rows if z['role']=='EMPTY_white'};P={a:initialize(arch) for a,(arch,_) in ARMS.items()};A={a:FixedRateAdam(P[a],rate) for a,(_,rate) in ARMS.items()};started=time.perf_counter();native_verified_npz(O/'checkpoints/round_000.npz',arrays(P,A));orders=[]
with (O/'updates.jsonl.gz').open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',mtime=0) as f:
 for n in range(1,ROUNDS+1):
  indices=order(n);orders.append(indices);totals={a:0. for a in ARMS}
  for i in indices:
   real=fit[i];blank=empty[len(real['X'])]
   for row in (real,blank):
    for arm,(arch,rate) in ARMS.items():
     loss,G=objective(arch,row['X'],P[arm],row['target']);norm=A[arm].update(P[arm],G);totals[arm]+=loss;f.write((json.dumps(dict(round=n,index=i,row=row['id'],arm=arm,step=A[arm].steps,loss=loss,unclipped_gradient_norm=norm),separators=(',',':'))+'\n').encode())
  if n%20==0:
   f.flush();native_verified_npz(O/f'checkpoints/round_{n:03d}.npz',arrays(P,A));dump(O/'progress.json',dict(round=n,steps={a:b.steps for a,b in A.items()},mean_training_loss={a:z/48 for a,z in totals.items()},seconds=time.perf_counter()-started));print(load(O/'progress.json'),flush=True)
dump(O/'train_orders.json',orders);outputs=[];metrics={};predictions={}
for arm,(arch,rate) in ARMS.items():
 groups={}
 for row in rows:
  z=logits(arch,row['X'],P[arm]);pred=greedy_decode(z);loss=loss_gradient(z,row['target'])[0];selected=-loss_gradient(z,pred)[0];record=dict(arm=arm,id=row['id'],role=row['role'],target=row['target'],predicted=pred,edit_errors=edit_distance(row['target'],pred),exact=pred==row['target'],reference_CTC_loss=loss,selected_log_probability=selected);outputs.append(record);groups.setdefault(row['role'],[]).append(record)
 arm_metrics={}
 for role,values in groups.items():
  labels=sum(len(z['target']) for z in values);errors=sum(z['edit_errors'] for z in values);arm_metrics[role]=dict(lines=len(values),reference_labels=labels,edit_errors=errors,CER=errors/labels if labels else None,exact_lines=sum(z['exact'] for z in values),empty_decodes=sum(not z['predicted'] for z in values))
 metrics[arm]=arm_metrics;predictions[arm]=dict(FIT_exact=arm_metrics['FIT']['exact_lines']==24,wide_probe_CER=arm_metrics['PROBE_wide']['CER']<=.05,white_empty=arm_metrics['EMPTY_white']['empty_decodes']==arm_metrics['EMPTY_white']['lines']);predictions[arm]['joint']=all(predictions[arm].values())
dump(O/'endpoint_outputs.json',outputs);dump(O/'summary.json',dict(arms=metrics,predictions=predictions,at_least_one_joint=any(z['joint'] for z in predictions.values()),rounds=ROUNDS,updates_per_arm=14400,source_free_only=True,no_language_mapping=True,no_historical_CAL_native_exposure=True));dump(O/'execution.json',dict(seconds=time.perf_counter()-started,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),CPU_only=True));print(load(O/'summary.json'),flush=True)
