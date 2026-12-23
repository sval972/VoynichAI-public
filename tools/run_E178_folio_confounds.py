from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.statistics.folio_confounds import generate,association,support,NAMES
from src.imaging.native_checkpoint_io import native_verified_npz
O=Path('results/E178/v1');r=load('data/metadata/E178_preregistration.json');assert not (O/'cohorts.json').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
(O/'cohorts').mkdir();records=[];started=time.perf_counter()
for m in range(4):
 for strength in (0,1):
  for replicate in range(20):
   index=len(records);z=generate(m,strength,replicate);hist=z['hist'];hand=z['hand'];category=z['category'];observed=association(hist,hand,category);rng=np.random.default_rng(1789000+index);global_labels=[];conditional_labels=[];global_stats=[];conditional_stats=[]
   for p in range(199):
    gl=rng.permutation(category);cl=category.copy()
    for h in (0,1):selected=np.flatnonzero(hand==h);cl[selected]=rng.permutation(category[selected])
    global_labels.append(gl);conditional_labels.append(cl);global_stats.append(association(hist,hand,gl)[0]);conditional_stats.append(association(hist,hand,cl)[1])
   gt=sum(v>=observed[0]-1e-12 for v in global_stats);ct=sum(v>=observed[1]-1e-12 for v in conditional_stats);supports=support(hand,category,z['fold']);path=O/'cohorts'/f'cohort_{index:03d}.npz';native_verified_npz(path,dict(**{k:v for k,v in z.items() if k!='seed'},global_permuted_labels=np.stack(global_labels),conditional_permuted_labels=np.stack(conditional_labels),global_statistics=np.asarray(global_stats),conditional_statistics=np.asarray(conditional_stats)));records.append(dict(cohort=index,matrix=NAMES[m],matrix_index=m,strength=(0.,.25)[strength],strength_index=strength,replicate=replicate,seed=z['seed'],permutation_seed=1789000+index,folios=48,tokens=9600,observed_marginal_information_bits=observed[0],observed_conditional_information_bits=observed[1],global_tail=gt,conditional_tail=ct,global_p=(1+gt)/200,conditional_p=(1+ct)/200,support=supports,all_hands_support_ready=all(q['ready'] for q in supports),path=path.as_posix(),sha256=sha(path)));dump(O/'progress.json',dict(cohorts=len(records),total=160,seconds=time.perf_counter()-started))
   if len(records)%20==0:print(dict(cohorts=len(records),seconds=time.perf_counter()-started),flush=True)
assert len(records)==160;dump(O/'cohorts.json',records);aggregates=[]
for m in NAMES:
 for strength in (0.,.25):
  selected=[z for z in records if z['matrix']==m and z['strength']==strength];aggregates.append(dict(matrix=m,strength=strength,cohorts=20,global_detections=sum(z['global_p']<=.05 for z in selected),conditional_detections=sum(z['conditional_p']<=.05 for z in selected),ready_hand_contrasts=sum(z['ready'] for z in selected[0]['support']),all_hands_support_ready=all(z['all_hands_support_ready'] for z in selected),minimum_global_p=min(z['global_p'] for z in selected),maximum_global_p=max(z['global_p'] for z in selected),minimum_conditional_p=min(z['conditional_p'] for z in selected),maximum_conditional_p=max(z['conditional_p'] for z in selected)))
def a(matrix,strength):return next(z for z in aggregates if z['matrix']==matrix and z['strength']==strength)
exact=all(abs(z['observed_conditional_information_bits'])<=1e-12 and z['conditional_p']==1 and not z['all_hands_support_ready'] for z in records if z['matrix']=='exact_confounded');marginal=a('exact_confounded',0.)['global_detections']>=18;power=a('crossed',.25)['conditional_detections']>=18;null=a('crossed',0.)['conditional_detections']<=5;overlap=all(z['ready_hand_contrasts']=={'crossed':2,'exact_confounded':0,'near_confounded':0,'partial':1}[z['matrix']] for z in aggregates);dump(O/'aggregates.json',aggregates);dump(O/'summary.json',dict(cohorts=160,generated_folios=7680,generated_tokens=1536000,permutation_statistics=63680,exact_confounding_prediction_pass=exact,marginal_hand_only_detection_prediction_pass=marginal,crossed_added_effect_detection_prediction_pass=power,crossed_hand_only_detection_prediction_pass=null,support_prediction_pass=overlap,all_illustrative_predictions_pass=exact and marginal and power and null and overlap,semantic_or_language_evidence=False,manuscript_content_parsed=False));dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(load(O/'summary.json'))
