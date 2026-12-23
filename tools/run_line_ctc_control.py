from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from src.imaging.line_ctc_control import ALPHABET,features,encode,weight_loss_gradient,Adam,score_rows
from src.imaging.qualified_lines import ctc_minimum_steps
from tools.run_positional_inventory import load,dump,sha

def main():
 O=Path('results/E145/v1');r=load('data/metadata/E145_preregistration.json');assert sha(r['protocol'])==r['sha256']
 for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
 started=time.perf_counter();contract=load('results/E143/v1/line_contract.json');im=Image.open('data/raw/E083_sources/biblia_sample1.jpg');rows=[];views=[];(O/'views').mkdir();(O/'checkpoints').mkdir();arrays={}
 for c in contract:
  if not c['eligibility']['eligible']:continue
  assert sha(c['mask_path'])==c['mask_sha256'];gray=np.asarray(im.crop(c['original_rectangle']).convert('L'));mask=np.asarray(Image.open(c['mask_path']))>0;X,view=features(gray,mask);target=encode(c['eligibility']['codepoints']);row=dict(index=c['index'],role=c['role'],features=X,target_labels=target);rows.append(row);arrays[f'line_{c["index"]:03d}']=X;p=O/'views'/f'line_{c["index"]:03d}.png';Image.fromarray(view).save(p);views.append(dict(index=c['index'],path=p.as_posix(),sha256=sha(p),dimensions=list(Image.open(p).size),T=len(X),features=41,target_labels=target,min_steps=ctc_minimum_steps(target),mask_sha256=c['mask_sha256'],source_rectangle=c['original_rectangle']))
 np.savez_compressed(O/'features.npz',**arrays);dump(O/'view_manifest.json',views);fit=[z for z in rows if z['role']=='fit'];dev=[z for z in rows if z['role']=='development'];assert len(fit)==19 and len(dev)==23;donors={z['index']:fit[(k+1)%len(fit)] for k,z in enumerate(fit)};feasible=all(len(z['features'])>=ctc_minimum_steps(z['target_labels']) for z in rows) and all(len(z['features'])>=ctc_minimum_steps(donors[z['index']]['target_labels']) for z in fit);dump(O/'preflight.json',dict(feasible=feasible,rows=len(rows),fit=19,development=23,resized_max_width=max(v['dimensions'][0] for v in views),max_T=max(v['T'] for v in views),feature_arrays_sha256=sha(O/'features.npz'),cyclic_donors={str(k):v['index'] for k,v in donors.items()},all_source_masks_retained=True))
 if not feasible:
  dump(O/'execution.json',dict(status='readiness_fail',created_utc=datetime.now(timezone.utc).isoformat(),completed_epochs=0,seconds=time.perf_counter()-started));print('Readiness failure: no training');return
 initial=np.random.default_rng(20261002).normal(0,.01,(41,len(ALPHABET)));Ws={arm:initial.copy() for arm in ['paired','mispaired']};opts={arm:Adam(initial.shape) for arm in Ws};initial_outputs,_=score_rows(rows,initial);_,initial_fit=score_rows(fit,initial);_,initial_dev=score_rows(dev,initial);dump(O/'initial_outputs.json',initial_outputs);dump(O/'initial_metrics.json',dict(fit=initial_fit,development=initial_dev));records=[];checkpoints=[]
 def checkpoint(epoch):
  p=O/'checkpoints'/f'epoch_{epoch:03d}.npz';assert not p.exists();np.savez_compressed(p,**{f'{arm}_{key}':value for arm in Ws for key,value in [('W',Ws[arm]),('m',opts[arm].m),('v',opts[arm].v),('steps',np.array(opts[arm].steps))]});checkpoints.append(dict(epoch=epoch,path=p.as_posix(),sha256=sha(p),created_utc=datetime.now(timezone.utc).isoformat(),equal_steps=opts['paired'].steps==opts['mispaired'].steps,steps_per_arm=opts['paired'].steps));dump(O/'checkpoint_manifest.json',checkpoints);dump(O/'training_epochs.json',records)
 checkpoint(0);completed=0
 for epoch in range(1,61):
  order=np.random.default_rng(20261002+epoch).permutation(len(fit));losses={a:[] for a in Ws};norms={a:[] for a in Ws}
  for k in order:
   row=fit[int(k)]
   for arm in Ws:
    target=row['target_labels'] if arm=='paired' else donors[row['index']]['target_labels'];loss,g=weight_loss_gradient(row['features'],Ws[arm],target);losses[arm].append(loss);norms[arm].append(opts[arm].update(Ws[arm],g))
  completed=epoch;rec=dict(epoch=epoch,created_utc=datetime.now(timezone.utc).isoformat(),source_order=[fit[int(k)]['index'] for k in order],steps_per_arm=opts['paired'].steps,online_preupdate_objective_mean={a:float(np.mean(losses[a])) for a in Ws},max_preclip_gradient_norm={a:max(norms[a]) for a in Ws},seconds=time.perf_counter()-started)
  if epoch%5==0:
   rec['original_fit_metrics']={a:score_rows(fit,Ws[a])[1] for a in Ws}
  records.append(rec)
  if epoch%5==0:checkpoint(epoch);print(dict(epoch=epoch,seconds=round(rec['seconds'],2),objective=rec['online_preupdate_objective_mean'],fit_CER={a:rec['original_fit_metrics'][a]['CER'] for a in Ws}),flush=True)
  if time.perf_counter()-started>=600:
   if checkpoints[-1]['epoch']!=epoch:checkpoint(epoch)
   break
 if checkpoints[-1]['epoch']!=completed:checkpoint(completed)
 final_outputs=[];metrics={}
 for arm in Ws:
  f,fm=score_rows(fit,Ws[arm]);d,dm=score_rows(dev,Ws[arm]);b,bm=score_rows(dev,Ws[arm],True);metrics[arm]=dict(fit=fm,development=dm,blank_development=bm)
  for outputs,view in [(f+d,'actual'),(b,'blank')]:
   for out in outputs:final_outputs.append(dict(arm=arm,image_view=view,**out))
 dump(O/'final_outputs.json',final_outputs);primary=completed==60 and metrics['paired']['development']['edit_errors']<metrics['mispaired']['development']['edit_errors'] and metrics['paired']['development']['edit_errors']<metrics['paired']['blank_development']['edit_errors'] and metrics['paired']['fit']['edit_errors']<initial_fit['edit_errors'];dump(O/'summary.json',dict(epochs_completed=completed,full_balanced_budget_completed=completed==60,steps_per_arm=opts['paired'].steps,initial=dict(fit=initial_fit,development=initial_dev),final=metrics,primary_image_dependence_prediction_pass=primary,adaptive_one_page_development=True,glyph_truth_certified=False));dump(O/'execution.json',dict(status='complete' if completed==60 else 'wall_cap_partial',created_utc=datetime.now(timezone.utc).isoformat(),completed_epochs=completed,seconds=time.perf_counter()-started,CPU_only=True,GPU_used=False,new_native_data=False,source_edits=False,total_artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),numpy_version=np.__version__,Pillow_version=Image.__version__,python_version=sys.version));print(load(O/'summary.json'),flush=True)
if __name__=='__main__':main()
