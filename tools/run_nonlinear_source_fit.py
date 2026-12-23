from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from src.imaging.nonlinear_ctc import initialize,objective_gradients,JointAdam
from src.imaging.nonlinear_scores import score_example,aggregate
from src.imaging.line_ctc_control import encode
from src.imaging.qualified_lines import ctc_minimum_steps
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E153/v1');r=load('data/metadata/E153_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
started=time.perf_counter();features=np.load('results/E145/v1/features.npz');contract=load('results/E143/v1/line_contract.json');rows=[];manifest=[]
for c in contract:
 if not c['eligibility']['eligible']:continue
 X=features[f'line_{c["index"]:03d}'];blank=np.zeros_like(X);blank[:,-1]=1;target=encode(c['eligibility']['codepoints']);rows.append(dict(index=c['index'],role='source1_fit',legacy_role=c['role'],features=X,blank_features=blank,target_labels=target));manifest.append(dict(index=c['index'],new_role='FIT',legacy_role=c['role'],target_codepoints=c['eligibility']['codepoints'],feature_key=f'line_{c["index"]:03d}',feature_source='results/E145/v1/features.npz',feature_source_sha256=sha('results/E145/v1/features.npz'),matched_empty_control_T=len(X),glyph_truth_certified=False))
assert len(rows)==42;dump(O/'training_manifest.json',manifest);donors={z['index']:rows[(k+1)%42] for k,z in enumerate(rows)};feasible=all(len(z['features'])>=ctc_minimum_steps(donors[z['index']]['target_labels']) and len(z['features'])>=ctc_minimum_steps(z['target_labels']) for z in rows);dump(O/'preflight.json',dict(feasible=feasible,positive_rows=42,matched_empty_rows=42,epochs=200,planned_updates_per_arm=16800,source2_image_still_unacquired=not Path('data/raw/E083_sources/biblia_sample2.jpg').exists(),cyclic_donors={str(k):z['index'] for k,z in donors.items()}));assert feasible
parameters={a:initialize() for a in ('paired','mispaired')};optimizers={a:JointAdam(p) for a,p in parameters.items()};records=[];checkpoints=[];(O/'checkpoints').mkdir()
def checkpoint(epoch):
 p=O/'checkpoints'/f'epoch_{epoch:03d}.npz';assert not p.exists();arrays={}
 for arm in parameters:
  for name,W in parameters[arm].items():arrays[arm+'_'+name]=W;arrays[arm+'_m_'+name]=optimizers[arm].m[name];arrays[arm+'_v_'+name]=optimizers[arm].v[name]
  arrays[arm+'_steps']=np.array(optimizers[arm].steps)
 np.savez_compressed(p,**arrays);checkpoints.append(dict(epoch=epoch,path=p.as_posix(),sha256=sha(p),created_utc=datetime.now(timezone.utc).isoformat(),steps_per_arm=optimizers['paired'].steps,equal_steps=optimizers['paired'].steps==optimizers['mispaired'].steps));dump(O/'checkpoint_manifest.json',checkpoints);dump(O/'training_epochs.json',records)
checkpoint(0);initial_outputs=[]
for arm,p in parameters.items():
 for row in rows:initial_outputs.append(dict(arm=arm,**score_example(row,p,'greedy')))
dump(O/'initial_outputs.json',initial_outputs);dump(O/'initial_metrics.json',{a:aggregate([z for z in initial_outputs if z['arm']==a]) for a in parameters});completed=0
for epoch in range(1,201):
 order=np.random.default_rng(20261002+epoch).permutation(42);objectives={a:{'real':[],'empty':[]} for a in parameters};norms={a:[] for a in parameters}
 for k in order:
  row=rows[int(k)]
  for kind in ('real','empty'):
   X=row['features'] if kind=='real' else row['blank_features']
   for arm,p in parameters.items():
    target=(row['target_labels'] if arm=='paired' else donors[row['index']]['target_labels']) if kind=='real' else [];loss,g=objective_gradients(X,p,target);objectives[arm][kind].append(loss);norms[arm].append(optimizers[arm].update(p,g))
 completed=epoch;rec=dict(epoch=epoch,created_utc=datetime.now(timezone.utc).isoformat(),source_order=[rows[int(k)]['index'] for k in order],steps_per_arm=optimizers['paired'].steps,online_preupdate_objective_mean={a:{kind:float(np.mean(v)) for kind,v in groups.items()} for a,groups in objectives.items()},max_preclip_gradient_norm={a:max(v) for a,v in norms.items()},seconds=time.perf_counter()-started)
 if epoch%20==0:rec['original_fit_greedy_metrics']={a:aggregate([score_example(row,p,'greedy') for row in rows]) for a,p in parameters.items()}
 records.append(rec)
 if epoch%20==0:checkpoint(epoch);print(dict(epoch=epoch,seconds=round(rec['seconds'],2),objective=rec['online_preupdate_objective_mean'],fit_CER={a:m['CER'] for a,m in rec['original_fit_greedy_metrics'].items()}),flush=True)
 if time.perf_counter()-started>=480:
  if checkpoints[-1]['epoch']!=epoch:checkpoint(epoch)
  break
if checkpoints[-1]['epoch']!=completed:checkpoint(completed)
final_model=checkpoints[-1];dump(O/'final_model_freeze.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),model_path=final_model['path'],model_sha256=final_model['sha256'],completed_epochs=completed,protocol_sha256=r['sha256'],source2_image_not_acquired=True,source2_XML_already_exposed=True,weight_updates_finished=True))
blanks=[]
for T in (40,80,160,320):
 X=np.zeros((T,41));X[:,-1]=1;blanks.append(dict(index=f'blank_T{T:03d}',role='software_blank',features=X,target_labels=[]))
outputs=[];tasks=[(arm,mode,row) for arm in parameters for mode in ('greedy','beam32') for row in rows+blanks]
with (O/'final_outputs.jsonl').open('x',encoding='utf-8') as f:
 for arm,mode,row in tasks:
  out=dict(arm=arm,**score_example(row,parameters[arm],mode));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%20==0:dump(O/'inference_progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-started));print(dict(inference_completed=len(outputs),total=len(tasks),seconds=round(time.perf_counter()-started,2)),flush=True)
  if time.perf_counter()-started>=600:break
metrics=[]
for arm in parameters:
 for mode in ('greedy','beam32'):
  for role in ('source1_fit','software_blank'):
   subset=[z for z in outputs if (z['arm'],z['mode'],z['role'])==(arm,mode,role)]
   if subset:metrics.append(dict(arm=arm,mode=mode,role=role,**aggregate(subset)))
dump(O/'metrics.json',metrics);full=completed==200 and len(outputs)==len(tasks)
def metric(arm,mode,role):return next((z for z in metrics if (z['arm'],z['mode'],z['role'])==(arm,mode,role)),None)
pair=metric('paired','beam32','source1_fit');wrong=metric('mispaired','beam32','source1_fit');nulls=[metric('paired',mode,'software_blank') for mode in ('greedy','beam32')];fit_pass=full and pair is not None and wrong is not None and pair['CER']<=.5 and pair['edit_errors']<wrong['edit_errors'];null_pass=full and all(m is not None and m['lines']==4 and m['nonempty_outputs']==0 for m in nulls);summary=dict(full_budget_completed=full,completed_epochs=completed,updates_per_arm=optimizers['paired'].steps,outputs=len(outputs),tasks=len(tasks),paired_source_fit_beam32=pair,mispaired_source_fit_beam32=wrong,source_fit_prediction_pass=fit_pass,empty_refusal_prediction_pass=null_pass,primary_engineering_prediction_pass=fit_pass and null_pass,all_source1_rows_now_fit=True,source2_pixels_used=False,new_native_data=False);dump(O/'summary.json',summary);dump(O/'execution.json',dict(status='complete' if full else 'wall_cap_partial',created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,GPU_used=False,new_native_data=False,source2_pixels_used=False,total_artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
