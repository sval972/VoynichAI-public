"""Read-only frozen emissions with explicitly labelled score repetition."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json,hashlib
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.line_ctc_control import features
from src.imaging.background_controls import background,FAMILIES
from src.imaging.nonlinear_ctc import forward
from src.imaging.null_posterior_diagnosis import repeat_scores,null_score
from src.imaging.verified_checkpoint_io import verified_npz
O=Path('results/E163/v1');r=load('data/metadata/E163_preregistration.json')
assert not (O/'score_blocks.npz').exists() and not (O/'outputs.jsonl').exists()
assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
arms=('paired_white','mispaired_white','paired_varied','mispaired_varied')
archive=np.load('results/E162/v2/checkpoints/round_600.npz')
params={a:{k:archive[a+'_'+k] for k in ('W1','W2')} for a in arms}
started=time.perf_counter();blocks={};manifest=[]
for T in (40,80,160,320):
 for family in FAMILIES:
  for A in (0,8,24,64):
   gray=background(T,family,A);X,_=features(gray,np.ones_like(gray,dtype=bool));index=f'background:{T}:{family}:{A}'
   for arm in arms:
    key=f'{arm}__{T}__{family}__{A}';logits=forward(X,params[arm])[0];blocks[key]=logits
    manifest.append(dict(index=index,arm=arm,key=key,T=T,family=family,amplitude=A,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest(),features_sha256=hashlib.sha256(X.tobytes()).hexdigest(),scores_sha256=hashlib.sha256(logits.tobytes()).hexdigest()))
verified_npz(O/'score_blocks.npz',blocks);dump(O/'score_manifest.json',manifest)
tasks=[]
for arm in arms:
 for mode in ('greedy','beam32'):
  for z in manifest:
   if z['arm']==arm:tasks.append((arm,mode,'original_grid',z,1))
  for z in manifest:
   if z['arm']==arm and z['T']==40:
    for n in (1,2,4,8):tasks.append((arm,mode,'score_repetition',z,n))
outputs=[]
with (O/'outputs.jsonl').open('x',encoding='utf-8') as f:
 for arm,mode,role,z,n in tasks:
  logits=blocks[z['key']] if role=='original_grid' else repeat_scores(blocks[z['key']],n)
  out=dict(arm=arm,role=role,base_index=z['index'],base_key=z['key'],family=z['family'],amplitude=z['amplitude'],repeat=n,**null_score(logits,mode))
  outputs.append(out);f.write(json.dumps(out,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%32==0:dump(O/'progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-started));print(dict(outputs=len(outputs),seconds=time.perf_counter()-started),flush=True)
  if time.perf_counter()-started>=r['scoring_wall_cap_seconds']:break
metrics=[]
for arm in arms:
 for mode in ('greedy','beam32'):
  for role in ('original_grid','score_repetition'):
   S=[z for z in outputs if (z['arm'],z['mode'],z['role'])==(arm,mode,role)]
   metrics.append(dict(arm=arm,mode=mode,role=role,cases=len(S),nonempty_outputs=sum(z['decoded_length']>0 for z in S),decoded_labels=sum(z['decoded_length'] for z in S),nonempty_despite_all_frames_blank=sum(z['decoded_length']>0 and z['all_frames_argmax_blank'] for z in S)))
original=[z for z in outputs if (z['arm'],z['mode'],z['role'])==('paired_varied','beam32','original_grid') and z['decoded_length']>0]
repeat=[z for z in outputs if (z['arm'],z['mode'],z['role'])==('paired_varied','beam32','score_repetition') and z['repeat']>1 and not z['greedy_labels'] and z['decoded_length']>0]
full=len(outputs)==len(tasks)==1024
summary=dict(full_completed=full,outputs=len(outputs),extracted_blocks=len(blocks),prediction1_pass=full and bool(original) and all(z['selected_minus_empty_log_probability']>0 for z in original),prediction2_pass=full and bool(repeat),original_paired_varied_nonempty=[{k:z[k] for k in ('base_index','predicted_labels','greedy_labels','nonblank_argmax_frames','empty_log_probability','exact_selected_log_probability','selected_minus_empty_log_probability','all_frames_argmax_blank')} for z in original],repeated_paired_varied_beam_only=[{k:z[k] for k in ('base_index','repeat','T','predicted_labels','selected_minus_empty_log_probability')} for z in repeat],model_updates=0,CAL_FINAL_author_test_native_exposed=False)
dump(O/'metrics.json',metrics);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
