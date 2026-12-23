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
from src.imaging.weighted_empty_ctc import weighted_empty_objective
from src.imaging.nonlinear_scores import score_example,aggregate
from src.imaging.line_ctc_control import features,encode
from src.imaging.qualified_lines import ctc_minimum_steps
from src.imaging.background_controls import background,FAMILIES
O=Path('results/E165/v1');r=load('data/metadata/E165_preregistration.json');assert not (O/'training_manifest.json').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
rows={};groups={};manifest=[]
for source in ('fit01','fit02','fit03','fit04'):
 P=Path('results/E160/v1')/source;F=np.load(P/'features.npz');groups[source]=[]
 for c in load(P/'line_contract.json'):
  if not c['evaluation_ready']:continue
  key=f'{source}:{c["index"]:03d}';X=F[c['feature_key']];rows[key]=dict(index=key,role=source,features=X,target_labels=encode(c['target_codepoints']));groups[source].append(key);manifest.append(dict(key=key,source=source,index=c['index'],feature_key=c['feature_key'],feature_source=(P/'features.npz').as_posix(),target_codepoints=c['target_codepoints'],T=len(X),role='FIT'))
donors={k:values[(i+1)%len(values)] for source,values in groups.items() for i,k in enumerate(values)};assert len(rows)==92 and all(len(z['features'])>=ctc_minimum_steps(rows[donors[k]]['target_labels']) for k,z in rows.items());assert manifest==load('results/E161/v1/training_manifest.json') and donors==load('results/E161/v1/preflight.json')['cyclic_donors'];dump(O/'training_manifest.json',manifest);dump(O/'preflight.json',dict(groups=groups,cyclic_donors=donors,rows=92,donor_feasible=True,draws_per_source_per_round=8,rounds=800,cumulative_updates_per_arm=51200,new_updates_per_arm=12800,all_groups_retained_despite_E160_gate_failure=True))
arms=('paired_1','mispaired_1','paired_4','mispaired_4');assert sha(r['starting_checkpoint'])==r['starting_checkpoint_sha256'];archive=np.load(r['starting_checkpoint']);parents={a:'paired_varied' if a.startswith('paired') else 'mispaired_varied' for a in arms};restored={a:restore_arm(archive,parents[a]) for a in arms};P={a:v[0] for a,v in restored.items()};opts={a:v[1] for a,v in restored.items()};assert all(o.steps==38400 for o in opts.values());sampler=BalancedCycles(groups)
for _ in range(600):sampler.next()
epochs=[];cps=[];counts=load('results/E162/v2/sample_counts.json');assert set(counts)==set(rows);(O/'checkpoints').mkdir();started=time.perf_counter();occurrence=19200

def checkpoint(round):
 p=O/'checkpoints'/f'round_{round:03d}.npz';assert not p.exists();arrays={}
 for arm in arms:
  for name,w in P[arm].items():arrays[arm+'_'+name]=w;arrays[arm+'_m_'+name]=opts[arm].m[name];arrays[arm+'_v_'+name]=opts[arm].v[name]
  arrays[arm+'_steps']=np.array(opts[arm].steps)
 verified_npz(p,arrays);cps.append(dict(round=round,path=p.as_posix(),sha256=sha(p),created_utc=datetime.now(timezone.utc).isoformat(),steps_per_arm=opts[arms[0]].steps));dump(O/'checkpoint_manifest.json',cps);dump(O/'training_rounds.json',epochs);dump(O/'sample_counts.json',counts)
checkpoint(600);completed=600
with (O/'empty_training_ledger.jsonl').open('x',encoding='utf-8') as f:
 for round in range(601,801):
  order=[k for source,k in sampler.next()];losses={a:{'real':[],'empty':[]} for a in arms};norms={a:[] for a in arms}
  for key in order:
   row=rows[key];counts[key]+=1;T=len(row['features']);recipe=empty_recipe(occurrence,T);gray=empty_raster(recipe);mix,_=features(gray,np.ones_like(gray,dtype=bool));white=np.zeros_like(row['features']);white[:,-1]=1;f.write(json.dumps(dict(occurrence=occurrence,key=key,recipe=recipe,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest()),separators=(',',':'))+'\n');occurrence+=1
   for kind in ('real','empty'):
    for arm in arms:
     X=row['features'] if kind=='real' else mix;target=(row['target_labels'] if arm.startswith('paired') else rows[donors[key]]['target_labels']) if kind=='real' else [];loss,g=weighted_empty_objective(X,P[arm],target,int(arm[-1]));losses[arm][kind].append(loss);norms[arm].append(opts[arm].update(P[arm],g))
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
   gray=background(T,family,A);X,_=features(gray,np.ones_like(gray,dtype=bool));nulls.append(dict(index=f'background:{T}:{family}:{A}',role='reused_letter_free_background',features=X,target_labels=[]))
prospective=[]
for T in (40,80,160,320):
 for A in (0,8,24,64):
  seed=165000+10000*T+A;gray=np.clip(np.rint(np.random.default_rng(seed).normal(255-A,A,(32,2*T))),0,255).astype(np.uint8);X,_=features(gray,np.ones_like(gray,dtype=bool));nulls.append(dict(index=f'prospective_Gaussian:{T}:{A}',role='prospective_Gaussian_background',features=X,target_labels=[]));prospective.append(dict(T=T,amplitude=A,seed=seed,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest(),features_sha256=hashlib.sha256(X.tobytes()).hexdigest()))
dump(O/'prospective_background_manifest.json',prospective)
outputs=[];tasks=[(a,mode,row) for a in arms for mode in ('greedy','beam32') for row in list(rows.values())+nulls];evalstart=time.perf_counter()
with (O/'final_outputs.jsonl').open('x',encoding='utf-8') as f:
 for arm,mode,row in tasks:
  out=dict(arm=arm,**score_example(row,P[arm],mode));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%43==0:dump(O/'inference_progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-evalstart));print(dict(outputs=len(outputs),total=len(tasks),seconds=time.perf_counter()-evalstart),flush=True)
  if time.perf_counter()-evalstart>=900:break
metrics=[dict(arm=a,mode=m,role=role,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'])==(a,m,role)])) for a in arms for m in ('greedy','beam32') for role in list(groups)+['reused_letter_free_background','prospective_Gaussian_background']];dump(O/'metrics.json',metrics);full=completed==800 and len(outputs)==len(tasks)
def metric(a,m,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g))
macro=[dict(arm=a,mode=m,source_macro_CER=float(np.mean([metric(a,m,g)['CER'] for g in groups])) if full else None) for a in arms for m in ('greedy','beam32')];dump(O/'macro_metrics.json',macro)
def source_macro(a):return next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32')
background_roles=('reused_letter_free_background','prospective_Gaussian_background')
fitpass=full and all(metric('paired_4','beam32',g)['CER']<=.5 and metric('paired_4','beam32',g)['CER']<metric('mispaired_4','beam32',g)['CER'] for g in groups)
nullpass=full and all(metric('paired_4',m,g)['nonempty_outputs']==0 for m in ('greedy','beam32') for g in background_roles)
tradeoff=full and source_macro('paired_4')<=source_macro('paired_1')+.05
contrasts=[dict(arm=a,mode=m,nonempty_outputs=sum(metric(a,m,g)['nonempty_outputs'] for g in background_roles),decoded_codepoints=sum(metric(a,m,g)['decoded_codepoints'] for g in background_roles)) for a in arms for m in ('greedy','beam32')];dump(O/'background_totals.json',contrasts)
secondary=full and next(z['nonempty_outputs'] for z in contrasts if z['arm']=='paired_4' and z['mode']=='beam32')<next(z['nonempty_outputs'] for z in contrasts if z['arm']=='paired_1' and z['mode']=='beam32')
summary=dict(full_budget_completed=full,completed_rounds=completed,updates_per_arm=opts[arms[0]].steps,new_updates_per_arm=opts[arms[0]].steps-38400,outputs=len(outputs),tasks=len(tasks),balanced_sample_counts={g:sum(counts[k] for k in v) for g,v in groups.items()},source_fit_prediction_pass=fitpass,background_refusal_prediction_pass=nullpass,reading_tradeoff_prediction_pass=tradeoff,primary_engineering_prediction_pass=fitpass and nullpass and tradeoff,secondary_null_improvement_pass=secondary,CAL_FINAL_author_test_native_exposed=False,source_glyph_truth_certified=False,training_only=True);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,evaluation_seconds=time.perf_counter()-evalstart,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
