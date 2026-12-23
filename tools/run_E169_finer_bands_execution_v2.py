from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json,hashlib
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.nonlinear_ctc import initialize,JointAdam
from src.imaging.finer_bands import finer_features,recover_coarse,parameter_count
from PIL import Image
from src.imaging.native_checkpoint_io import native_verified_npz as verified_npz
from src.imaging.ctc_checkpoint_state import restore_arm
import shutil
from src.imaging.balanced_fit import BalancedCycles,empty_recipe,empty_raster
from src.imaging.weighted_empty_ctc import weighted_empty_objective
from src.imaging.nonlinear_scores import score_example,aggregate
from src.imaging.line_ctc_control import features,encode
from src.imaging.qualified_lines import ctc_minimum_steps
from src.imaging.background_controls import background,FAMILIES
O=Path('results/E169/v2');r=load('data/metadata/E169_preregistration_v2.json');assert not (O/'training_manifest.json').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
parent=Path('results/E169/v1');archive=np.load(parent/'features.npz');manifest=load(parent/'training_manifest.json');pre=load(parent/'preflight.json');groups=pre['groups'];donors=pre['cyclic_donors'];rows={}
for name in ('features.npz','training_manifest.json','preflight.json'):
 shutil.copyfile(parent/name,O/name);assert sha(parent/name)==sha(O/name)
for c in manifest:rows[c['key']]=dict(index=c['key'],role=c['source'],features_by_architecture={kind:archive[c['feature_keys'][kind]] for kind in ('coarse','fine')},target_labels=encode(c['target_codepoints']))
assert len(rows)==92;arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');architecture={a:a.rsplit('_',1)[1] for a in arms};assert sha(r['starting_checkpoint'])==r['starting_checkpoint_sha256'];archive=np.load(r['starting_checkpoint']);restored={a:restore_arm(archive,a) for a in arms};P={a:z[0] for a,z in restored.items()};opts={a:z[1] for a,z in restored.items()};assert all(z.steps==8960 for z in opts.values());sampler=BalancedCycles(groups)
for _ in range(140):sampler.next()
epochs=[];cps=[];counts=load(parent/'sample_counts.json');assert set(counts)==set(rows);(O/'checkpoints').mkdir();started=time.perf_counter();occurrence=4480

def checkpoint(round):
 p=O/'checkpoints'/f'round_{round:03d}.npz';assert not p.exists();arrays={}
 for arm in arms:
  for name,w in P[arm].items():arrays[arm+'_'+name]=w;arrays[arm+'_m_'+name]=opts[arm].m[name];arrays[arm+'_v_'+name]=opts[arm].v[name]
  arrays[arm+'_steps']=np.array(opts[arm].steps)
 verified_npz(p,arrays);cps.append(dict(round=round,path=p.as_posix(),sha256=sha(p),created_utc=datetime.now(timezone.utc).isoformat(),steps_per_arm=opts[arms[0]].steps));dump(O/'checkpoint_manifest.json',cps);dump(O/'training_rounds.json',epochs);dump(O/'sample_counts.json',counts)
checkpoint(140);completed=140
with (O/'empty_training_ledger.jsonl').open('x',encoding='utf-8') as f:
 for round in range(141,601):
  order=[k for source,k in sampler.next()];losses={a:{'real':[],'empty':[]} for a in arms};norms={a:[] for a in arms}
  for key in order:
   row=rows[key];counts[key]+=1;T=len(row['features_by_architecture']['coarse']);recipe=empty_recipe(occurrence,T);gray=empty_raster(recipe);mix={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]};f.write(json.dumps(dict(occurrence=occurrence,key=key,recipe=recipe,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest()),separators=(',',':'))+'\n');occurrence+=1
   for kind in ('real','empty'):
    for arm in arms:
     X=row['features_by_architecture'][architecture[arm]] if kind=='real' else mix[architecture[arm]];target=(row['target_labels'] if arm.startswith('paired') else rows[donors[key]]['target_labels']) if kind=='real' else [];loss,g=weighted_empty_objective(X,P[arm],target,4);losses[arm][kind].append(loss);norms[arm].append(opts[arm].update(P[arm],g))
  f.flush();completed=round;rec=dict(round=round,created_utc=datetime.now(timezone.utc).isoformat(),source_order=order,steps_per_arm=opts[arms[0]].steps,online_preupdate_objective_mean={a:{k:float(np.mean(v)) for k,v in kinds.items()} for a,kinds in losses.items()},max_preclip_gradient_norm={a:max(v) for a,v in norms.items()},seconds=time.perf_counter()-started);epochs.append(rec)
  if round%20==0:checkpoint(round);print(dict(round=round,seconds=float(rec['seconds']),objectives=rec['online_preupdate_objective_mean']),flush=True)
  if time.perf_counter()-started>=1800:
   if cps[-1]['round']!=round:checkpoint(round)
   break
if cps[-1]['round']!=completed:checkpoint(completed)
freeze=dict(created_utc=datetime.now(timezone.utc).isoformat(),model_path=cps[-1]['path'],model_sha256=cps[-1]['sha256'],completed_rounds=completed,weight_updates_finished=True,original_fresh_initialization_seed=20261003,starting_checkpoint=r['starting_checkpoint'],starting_checkpoint_sha256=r['starting_checkpoint_sha256'],CAL_FINAL_author_test_native_exposed=False);dump(O/'final_model_freeze.json',freeze)
nulls=[]
for T in (40,80,160,320):
 for family in FAMILIES:
  for A in (0,8,24,64):
   gray=background(T,family,A);X,_=features(gray,np.ones_like(gray,dtype=bool));nulls.append(dict(index=f'background:{T}:{family}:{A}',role='reused_letter_free_background',features_by_architecture={'coarse':X,'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]},target_labels=[]))
prospective=[]
for T in (40,80,160,320):
 for A in (0,8,24,64):
  seed=169000+10000*T+A;gray=np.clip(np.rint(np.random.default_rng(seed).normal(255-A,A,(32,2*T))),0,255).astype(np.uint8);X,_=features(gray,np.ones_like(gray,dtype=bool));nulls.append(dict(index=f'prospective_Gaussian:{T}:{A}',role='prospective_Gaussian_background',features_by_architecture={'coarse':X,'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]},target_labels=[]));prospective.append(dict(T=T,amplitude=A,seed=seed,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest(),features_sha256={kind:hashlib.sha256(nulls[-1]['features_by_architecture'][kind].tobytes()).hexdigest() for kind in ('coarse','fine')}))
dump(O/'prospective_background_manifest.json',prospective)
outputs=[];tasks=[(a,mode,row) for a in arms for mode in ('greedy','beam32') for row in list(rows.values())+nulls];evalstart=time.perf_counter()
with (O/'final_outputs.jsonl').open('x',encoding='utf-8') as f:
 for arm,mode,row in tasks:
  out=dict(arm=arm,**score_example(dict(index=row['index'],role=row['role'],features=row['features_by_architecture'][architecture[arm]],target_labels=row['target_labels']),P[arm],mode));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%43==0:dump(O/'inference_progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-evalstart));print(dict(outputs=len(outputs),total=len(tasks),seconds=time.perf_counter()-evalstart),flush=True)
  if time.perf_counter()-evalstart>=1800:break
metrics=[dict(arm=a,mode=m,role=role,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'])==(a,m,role)])) for a in arms for m in ('greedy','beam32') for role in list(groups)+['reused_letter_free_background','prospective_Gaussian_background']];dump(O/'metrics.json',metrics);full=completed==600 and len(outputs)==len(tasks)
def metric(a,m,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g))
macro=[dict(arm=a,mode=m,source_macro_CER=float(np.mean([metric(a,m,g)['CER'] for g in groups])) if full else None) for a in arms for m in ('greedy','beam32')];dump(O/'macro_metrics.json',macro)
def source_macro(a):return next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32')
background_roles=('reused_letter_free_background','prospective_Gaussian_background')
practice=full and source_macro('paired_fine')<=source_macro('paired_coarse')-.02 and all(metric('paired_fine','beam32',g)['CER']<metric('mispaired_fine','beam32',g)['CER'] for g in groups)
fitpass=full and all(metric('paired_fine','beam32',g)['CER']<=.5 for g in groups)
nullpass=full and all(metric('paired_fine',m,g)['nonempty_outputs']==0 for m in ('greedy','beam32') for g in background_roles)
contrasts=[dict(arm=a,mode=m,nonempty_outputs=sum(metric(a,m,g)['nonempty_outputs'] for g in background_roles),decoded_codepoints=sum(metric(a,m,g)['decoded_codepoints'] for g in background_roles)) for a in arms for m in ('greedy','beam32')];dump(O/'background_totals.json',contrasts)
summary=dict(full_budget_completed=full,completed_rounds=completed,updates_per_arm=opts[arms[0]].steps,total_updates=sum(o.steps for o in opts.values()),new_unique_updates=sum(o.steps-8960 for o in opts.values()),outputs=len(outputs),tasks=len(tasks),balanced_sample_counts={g:sum(counts[k] for k in v) for g,v in groups.items()},primary_practice_prediction_pass=practice,source_fit_prediction_pass=fitpass,background_refusal_prediction_pass=nullpass,primary_engineering_prediction_pass=practice and fitpass and nullpass,CAL_source_CONTENT_or_pixels_parsed=False,FINAL_unselected_author_test_native_exposed=False,source_glyph_truth_certified=False,source_labels_changed=False,training_only=True);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,evaluation_seconds=time.perf_counter()-evalstart,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
