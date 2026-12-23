from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,json,time
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.background_controls import background,FAMILIES
from src.imaging.line_ctc_control import features
from src.imaging.nonlinear_scores import score_example,aggregate
O=Path('results/E156/v1');r=load('data/metadata/E156_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
start=time.perf_counter();(O/'rasters').mkdir();rows=[];recipes=[];matrices={}
for T in (40,80,160,320):
 for family in FAMILIES:
  for A in (0,8,24,64):
   key=f'T{T:03d}_{family}_A{A:02d}';gray=background(T,family,A);path=O/'rasters'/(key+'.png');Image.fromarray(gray).save(path);X,view=features(gray,np.ones_like(gray,dtype=bool));assert len(X)==T;rows.append(dict(index=key,role='constructed_background',features=X,target_labels=[],family=family,T=T,amplitude=A));matrices[key]=X;recipes.append(dict(index=key,family=family,T=T,amplitude=A,dimensions=[2*T,32],PNG=path.as_posix(),PNG_sha256=sha(path),pixel_sha256=__import__('hashlib').sha256(gray.tobytes()).hexdigest(),minimum=int(gray.min()),maximum=int(gray.max()),mean=float(gray.mean()),no_writing_inserted=True,software_white=A==0,noise_seed=156000+10000*T+100*FAMILIES.index(family)+A if family=='Gaussian_noise' else None))
dump(O/'recipes.json',recipes);np.savez_compressed(O/'features.npz',**matrices);model=np.load(r['model_path']);tasks=[(arm,mode,row) for arm in ('paired','mispaired') for mode in ('greedy','beam32') for row in rows];outputs=[]
with (O/'outputs.jsonl').open('x',encoding='utf-8') as f:
 for arm,mode,row in tasks:
  out=dict(arm=arm,family=row['family'],T=row['T'],amplitude=row['amplitude'],**score_example(row,{name:model[arm+'_'+name] for name in ('W1','W2')},mode));outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%32==0:dump(O/'progress.json',dict(outputs=len(outputs),planned=256,seconds=time.perf_counter()-start));print(dict(outputs=len(outputs),planned=256,seconds=round(time.perf_counter()-start,2)),flush=True)
  if time.perf_counter()-start>=180:break
metrics=[dict(arm=arm,mode=mode,**aggregate([z for z in outputs if (z['arm'],z['mode'])==(arm,mode)])) for arm in ('paired','mispaired') for mode in ('greedy','beam32')];strata=[]
for arm in ('paired','mispaired'):
 for mode in ('greedy','beam32'):
  for family in FAMILIES:
   for A in (0,8,24,64):strata.append(dict(arm=arm,mode=mode,family=family,amplitude=A,**aggregate([z for z in outputs if (z['arm'],z['mode'],z['family'],z['amplitude'])==(arm,mode,family,A)])))
dump(O/'metrics.json',metrics);dump(O/'strata.json',strata);full=len(outputs)==256;pair=[z for z in metrics if z['arm']=='paired'];summary=dict(rasters=64,deliberate_white_cases=16,unique_pixel_hashes=len({z['pixel_sha256'] for z in recipes}),outputs=len(outputs),planned=256,full_budget_completed=full,paired_metrics=pair,primary_refusal_prediction_pass=full and all(z['lines']==64 and z['nonempty_outputs']==0 for z in pair),white_nonempty_outputs=sum(z['decoded_length']>0 for z in outputs if z['amplitude']==0),new_native_data=False,model_refitted=False,real_scanned_background_certified=False,exploratory=True);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-start,CPU_only=True,total_new_artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
