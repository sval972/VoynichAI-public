from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json,hashlib
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.finer_bands import finer_features
from src.imaging.line_ctc_control import features,encode
from src.imaging.nonlinear_scores import score_example,aggregate
from src.imaging.background_controls import background,FAMILIES
O=Path('results/E169/v3');r=load('data/metadata/E169_preregistration_v3.json');assert not (O/'final_outputs.jsonl').exists()
assert sha(r['protocol'])==r['sha256']
for path,h in {**r['inputs'],**r['code']}.items():assert sha(path)==h,path
parent=Path('results/E169/v2');manifest=load(parent/'training_manifest.json');pre=load(parent/'preflight.json');groups=pre['groups'];archive=np.load(parent/'features.npz');rows={}
for c in manifest:rows[c['key']]=dict(index=c['key'],role=c['source'],features_by_architecture={kind:archive[c['feature_keys'][kind]] for kind in ('coarse','fine')},target_labels=encode(c['target_codepoints']))
assert len(rows)==92;arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');architecture={a:a.rsplit('_',1)[1] for a in arms}
freeze=load(parent/'final_model_freeze.json');assert freeze['completed_rounds']==600 and sha(freeze['model_path'])==r['endpoint_sha256']==freeze['model_sha256']
saved=np.load(freeze['model_path']);P={a:{k:saved[a+'_'+k].copy() for k in ('W1','W2')} for a in arms};assert all(int(saved[a+'_steps'])==38400 for a in arms)
completed=600;started=time.perf_counter();counts=load(parent/'sample_counts.json')
dump(O/'final_model_freeze.json',dict(**freeze,inference_execution='v3',new_weight_updates=0,parent_freeze_sha256=sha(parent/'final_model_freeze.json')))
nulls=[]
for T in (40,80,160,320):
 for family in FAMILIES:
  for A in (0,8,24,64):
   gray=background(T,family,A);X,_=features(gray,np.ones_like(gray,dtype=bool));nulls.append(dict(index=f'background:{T}:{family}:{A}',role='reused_letter_free_background',features_by_architecture={'coarse':X,'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]},target_labels=[]))
prospective=[]
for T in (40,80,160,320):
 for A in (0,8,24,64):
  seed=169000+10000*T+A;gray=np.clip(np.rint(np.random.default_rng(seed).normal(255-A,A,(32,2*T))),0,255).astype(np.uint8);X,_=features(gray,np.ones_like(gray,dtype=bool));nulls.append(dict(index=f'prospective_Gaussian:{T}:{A}',role='prospective_Gaussian_background',features_by_architecture={'coarse':X,'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]},target_labels=[]));prospective.append(dict(T=T,amplitude=A,seed=seed,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest(),features_sha256={kind:hashlib.sha256(nulls[-1]['features_by_architecture'][kind].tobytes()).hexdigest() for kind in ('coarse','fine')}))
assert prospective==load(parent/'prospective_background_manifest.json');dump(O/'prospective_background_manifest.json',prospective)
outputs=[];tasks=[(a,mode,row) for a in arms for mode in ('greedy','beam32') for row in list(rows.values())+nulls];evalstart=time.perf_counter()
with (O/'final_outputs.jsonl').open('x',encoding='utf-8') as f:
 for arm,mode,row in tasks:
  out=dict(arm=arm,**score_example(dict(index=row['index'],role=row['role'],features=row['features_by_architecture'][architecture[arm]],target_labels=row['target_labels']),P[arm],mode));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%43==0:dump(O/'inference_progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-evalstart));print(dict(outputs=len(outputs),total=len(tasks),seconds=time.perf_counter()-evalstart),flush=True)
  if time.perf_counter()-evalstart>=1800:break
old=[json.loads(z) for z in (parent/'final_outputs.jsonl').read_text(encoding='utf-8').splitlines()]
assert len(old)==319
for before,after in zip(old,outputs):
 assert {k:v for k,v in before.items() if k!='seconds'}=={k:v for k,v in after.items() if k!='seconds'},(before['arm'],before['mode'],before['index'])
dump(O/'preserved_prefix_comparison.json',dict(status='pass',rows_compared=len(old),old_raw_sha256=sha(parent/'final_outputs.jsonl'),excluded_fields=['seconds'],old_bytes_unchanged=True))
metrics=[dict(arm=a,mode=m,role=role,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['role'])==(a,m,role)])) for a in arms for m in ('greedy','beam32') for role in list(groups)+['reused_letter_free_background','prospective_Gaussian_background']];dump(O/'metrics.json',metrics);full=completed==600 and len(outputs)==len(tasks)
def metric(a,m,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g))
macro=[dict(arm=a,mode=m,source_macro_CER=float(np.mean([metric(a,m,g)['CER'] for g in groups])) if full else None) for a in arms for m in ('greedy','beam32')];dump(O/'macro_metrics.json',macro)
def source_macro(a):return next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32')
background_roles=('reused_letter_free_background','prospective_Gaussian_background')
practice=full and source_macro('paired_fine')<=source_macro('paired_coarse')-.02 and all(metric('paired_fine','beam32',g)['CER']<metric('mispaired_fine','beam32',g)['CER'] for g in groups)
fitpass=full and all(metric('paired_fine','beam32',g)['CER']<=.5 for g in groups)
nullpass=full and all(metric('paired_fine',m,g)['nonempty_outputs']==0 for m in ('greedy','beam32') for g in background_roles)
contrasts=[dict(arm=a,mode=m,nonempty_outputs=sum(metric(a,m,g)['nonempty_outputs'] for g in background_roles),decoded_codepoints=sum(metric(a,m,g)['decoded_codepoints'] for g in background_roles)) for a in arms for m in ('greedy','beam32')];dump(O/'background_totals.json',contrasts)
summary=dict(full_budget_completed=full,completed_rounds=completed,updates_per_arm=38400,total_updates=153600,new_unique_updates=117760,new_weight_updates_this_execution=0,outputs=len(outputs),tasks=len(tasks),balanced_sample_counts={g:sum(counts[k] for k in v) for g,v in groups.items()},primary_practice_prediction_pass=practice,source_fit_prediction_pass=fitpass,background_refusal_prediction_pass=nullpass,primary_engineering_prediction_pass=practice and fitpass and nullpass,CAL_source_CONTENT_or_pixels_parsed=False,FINAL_unselected_author_test_native_exposed=False,source_glyph_truth_certified=False,source_labels_changed=False,training_only=True);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,evaluation_seconds=time.perf_counter()-evalstart,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
