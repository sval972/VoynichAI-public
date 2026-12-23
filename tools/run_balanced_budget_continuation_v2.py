from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json,hashlib
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.ctc_checkpoint_state import restore_arm
from src.imaging.verified_checkpoint_io import verified_npz
from src.imaging.balanced_fit import BalancedCycles,empty_recipe,empty_raster
from src.imaging.nonlinear_ctc import objective_gradients
from src.imaging.nonlinear_scores import score_example,aggregate
from src.imaging.line_ctc_control import features,encode
from src.imaging.qualified_lines import ctc_minimum_steps
from src.imaging.background_controls import background,FAMILIES
O=Path('results/E162/v2');r=load('data/metadata/E162_preregistration_v2.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
rows={};groups={};manifest=[]
for source in ('fit01','fit02','fit03','fit04'):
 P=Path('results/E160/v1')/source;F=np.load(P/'features.npz');groups[source]=[]
 for c in load(P/'line_contract.json'):
  if not c['evaluation_ready']:continue
  key=f'{source}:{c["index"]:03d}';X=F[c['feature_key']];rows[key]=dict(index=key,role=source,features=X,target_labels=encode(c['target_codepoints']));groups[source].append(key);manifest.append(dict(key=key,source=source,index=c['index'],feature_key=c['feature_key'],feature_source=(P/'features.npz').as_posix(),target_codepoints=c['target_codepoints'],T=len(X),role='FIT'))
donors={k:values[(i+1)%len(values)] for source,values in groups.items() for i,k in enumerate(values)};assert len(rows)==92 and all(len(z['features'])>=ctc_minimum_steps(rows[donors[k]]['target_labels']) for k,z in rows.items());assert manifest==load('results/E161/v1/training_manifest.json') and donors==load('results/E161/v1/preflight.json')['cyclic_donors'];dump(O/'training_manifest.json',manifest);dump(O/'preflight.json',dict(groups=groups,cyclic_donors=donors,rows=92,donor_feasible=True,draws_per_source_per_round=8,rounds=600,cumulative_updates_per_arm=38400,new_updates_per_arm=11520,all_groups_retained_despite_E160_gate_failure=True))
arms=('paired_white','mispaired_white','paired_varied','mispaired_varied');assert sha(r['starting_checkpoint'])==r['starting_checkpoint_sha256'];archive=np.load(r['starting_checkpoint']);restored={a:restore_arm(archive,a) for a in arms};P={a:v[0] for a,v in restored.items()};opts={a:v[1] for a,v in restored.items()};assert all(o.steps==26880 for o in opts.values());sampler=BalancedCycles(groups)
for _ in range(420):sampler.next()
epochs=[];cps=[];counts=load('results/E162/v1/sample_counts.json');assert set(counts)==set(rows);(O/'checkpoints').mkdir();started=time.perf_counter();occurrence=13440

def checkpoint(round):
 p=O/'checkpoints'/f'round_{round:03d}.npz';assert not p.exists();arrays={}
 for arm in arms:
  for name,w in P[arm].items():arrays[arm+'_'+name]=w;arrays[arm+'_m_'+name]=opts[arm].m[name];arrays[arm+'_v_'+name]=opts[arm].v[name]
  arrays[arm+'_steps']=np.array(opts[arm].steps)
 verified_npz(p,arrays);cps.append(dict(round=round,path=p.as_posix(),sha256=sha(p),created_utc=datetime.now(timezone.utc).isoformat(),steps_per_arm=opts[arms[0]].steps));dump(O/'checkpoint_manifest.json',cps);dump(O/'training_rounds.json',epochs);dump(O/'sample_counts.json',counts)
checkpoint(420);completed=420
with (O/'empty_training_ledger.jsonl').open('x',encoding='utf-8') as f:
 for round in range(421,601):
  order=[k for source,k in sampler.next()];losses={a:{'real':[],'empty':[]} for a in arms};norms={a:[] for a in arms}
  for key in order:
   row=rows[key];counts[key]+=1;T=len(row['features']);recipe=empty_recipe(occurrence,T);gray=empty_raster(recipe);mix,_=features(gray,np.ones_like(gray,dtype=bool));white=np.zeros_like(row['features']);white[:,-1]=1;f.write(json.dumps(dict(occurrence=occurrence,key=key,recipe=recipe,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest()),separators=(',',':'))+'\n');occurrence+=1
   for kind in ('real','empty'):
    for arm in arms:
     X=row['features'] if kind=='real' else (mix if arm.endswith('varied') else white);target=(row['target_labels'] if arm.startswith('paired') else rows[donors[key]]['target_labels']) if kind=='real' else [];loss,g=objective_gradients(X,P[arm],target);losses[arm][kind].append(loss);norms[arm].append(opts[arm].update(P[arm],g))
  f.flush();completed=round;rec=dict(round=round,created_utc=datetime.now(timezone.utc).isoformat(),source_order=order,steps_per_arm=opts[arms[0]].steps,online_preupdate_objective_mean={a:{k:float(np.mean(v)) for k,v in kinds.items()} for a,kinds in losses.items()},max_preclip_gradient_norm={a:max(v) for a,v in norms.items()},seconds=time.perf_counter()-started);epochs.append(rec)
  if round%20==0:checkpoint(round);print(dict(round=round,seconds=float(rec['seconds']),objectives=rec['online_preupdate_objective_mean']),flush=True)
  if time.perf_counter()-started>=600:
   if cps[-1]['round']!=round:checkpoint(round)
   break
if cps[-1]['round']!=completed:checkpoint(completed)
freeze=dict(created_utc=datetime.now(timezone.utc).isoformat(),model_path=cps[-1]['path'],model_sha256=cps[-1]['sha256'],completed_rounds=completed,weight_updates_finished=True,parent_checkpoint=r['starting_checkpoint'],parent_checkpoint_sha256=r['starting_checkpoint_sha256'],CAL_FINAL_author_test_native_exposed=False);dump(O/'final_model_freeze.json',freeze)
nulls=[]
for T in (40,80,160,320):
 for family in FAMILIES:
  for A in (0,8,24,64):
   gray=background(T,family,A);X,_=features(gray,np.ones_like(gray,dtype=bool));nulls.append(dict(index=f'background:{T}:{family}:{A}',role='letter_free_background',features=X,target_labels=[]))
outputs=[];tasks=[(a,mode,row) for a in arms for mode in ('greedy','beam32') for row in list(rows.values())+nulls];evalstart=time.perf_counter()
with (O/'final_outputs.jsonl').open('x',encoding='utf-8') as f:
 for arm,mode,row in tasks:
  out=dict(arm=arm,**score_example(row,P[arm],mode));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%39==0:dump(O/'inference_progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-evalstart));print(dict(outputs=len(outputs),total=len(tasks),seconds=time.perf_counter()-evalstart),flush=True)
  if time.perf_counter()-evalstart>=600:break
metrics=[dict(arm=a,mode=m,role=role,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'])==(a,m,role)])) for a in arms for m in ('greedy','beam32') for role in list(groups)+['letter_free_background']];dump(O/'metrics.json',metrics);full=completed==600 and len(outputs)==len(tasks)
def metric(a,m,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g))
fitpass=full and all(metric('paired_varied','beam32',g)['CER']<=.5 and metric('paired_varied','beam32',g)['CER']<metric('mispaired_varied','beam32',g)['CER'] for g in groups);nullpass=full and all(metric('paired_varied',m,'letter_free_background')['nonempty_outputs']==0 for m in ('greedy','beam32'));macro=[dict(arm=a,mode=m,source_macro_CER=float(np.mean([metric(a,m,g)['CER'] for g in groups])) if full else None) for a in arms for m in ('greedy','beam32')];dump(O/'macro_metrics.json',macro);oldmacro=load('results/E161/v1/macro_metrics.json');contrasts=[dict(arm=z['arm'],mode=z['mode'],round200_CER=next(q['source_macro_CER'] for q in oldmacro if (q['arm'],q['mode'])==(z['arm'],z['mode'])),round600_CER=z['source_macro_CER'],gain=(next(q['source_macro_CER'] for q in oldmacro if (q['arm'],q['mode'])==(z['arm'],z['mode']))-z['source_macro_CER']) if full else None) for z in macro];dump(O/'budget_contrasts.json',contrasts);budgetpass=full and all(z['gain']>0 for z in contrasts if z['arm'] in ('paired_white','paired_varied') and z['mode']=='beam32');summary=dict(full_budget_completed=full,completed_rounds=completed,updates_per_arm=opts[arms[0]].steps,new_updates_per_arm=opts[arms[0]].steps-26880,outputs=len(outputs),tasks=len(tasks),balanced_sample_counts={g:sum(counts[k] for k in v) for g,v in groups.items()},source_fit_prediction_pass=fitpass,background_refusal_prediction_pass=nullpass,primary_engineering_prediction_pass=fitpass and nullpass,secondary_budget_prediction_pass=budgetpass,CAL_FINAL_author_test_native_exposed=False,source_glyph_truth_certified=False,training_only=True);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,evaluation_seconds=time.perf_counter()-evalstart,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
