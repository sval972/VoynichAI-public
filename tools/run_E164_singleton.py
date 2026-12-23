from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,time,json
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.singleton_ctc import singleton_log_ratios,uniform_gap_bound
O=Path('results/E164/v1');r=load('data/metadata/E164_preregistration.json');assert not (O/'outputs.jsonl').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
F=np.load('results/E163/v1/score_blocks.npz');old=[json.loads(s) for s in Path('results/E163/v1/outputs.jsonl').read_text().splitlines() if s];tasks=[z for z in old if z['mode']=='beam32'];outputs=[];started=time.perf_counter()
with (O/'outputs.jsonl').open('x',encoding='utf-8') as f:
 for z in tasks:
  base=F[z['base_key']];a=base if z['role']=='original_grid' else np.tile(base,(z['repeat'],1));ratios=singleton_log_ratios(a);gaps=np.min(a[:,0,None]-a[:,1:],axis=0);blank=bool(np.all(a.argmax(axis=1)==0));bounds=[uniform_gap_bound(len(a),g) if g>=0 else None for g in gaps];best=int(ratios.argmax())+1
  out={k:z[k] for k in ('arm','role','base_index','base_key','repeat','T','family','amplitude')};out.update(singleton_log_ratios=ratios.tolist(),minimum_blank_gap_per_label=gaps.tolist(),uniform_gap_upper_bound_per_label=bounds,best_singleton_label=best,best_singleton_logratio=float(ratios[best-1]),singleton_beats_empty=bool(ratios[best-1]>0),all_frames_argmax_blank=blank,E163_beam_labels=z['predicted_labels'],E163_greedy_labels=z['greedy_labels'])
  outputs.append(out);f.write(json.dumps(out,separators=(',',':'))+'\n');f.flush()
  if len(outputs)%64==0:dump(O/'progress.json',dict(completed=len(outputs),total=len(tasks),seconds=time.perf_counter()-started));print(dict(matrices=len(outputs),seconds=time.perf_counter()-started),flush=True)
  if time.perf_counter()-started>=r['wall_cap_seconds']:break
metrics=[]
for arm in ('paired_white','mispaired_white','paired_varied','mispaired_varied'):
 for role in ('original_grid','score_repetition'):
  S=[z for z in outputs if (z['arm'],z['role'])==(arm,role)];metrics.append(dict(arm=arm,role=role,cases=len(S),singleton_certificate_cases=sum(z['singleton_beats_empty'] for z in S),certificate_despite_all_frames_blank=sum(z['singleton_beats_empty'] and z['all_frames_argmax_blank'] for z in S),beam_nonempty_without_singleton_certificate=sum(bool(z['E163_beam_labels']) and not z['singleton_beats_empty'] for z in S),beam_multiple_label_cases=sum(len(z['E163_beam_labels'])>1 for z in S)))
primary=[z for z in outputs if z['arm']=='paired_varied' and z['all_frames_argmax_blank'] and z['singleton_beats_empty']];secondary=[z for z in outputs if z['arm']=='paired_varied' and len(z['E163_beam_labels'])==1];full=len(outputs)==len(tasks)==512
summary=dict(full_completed=full,matrices=len(outputs),singleton_ratios=29*len(outputs),primary_pass=full and bool(primary),secondary_pass=full and bool(secondary) and all(z['singleton_log_ratios'][z['E163_beam_labels'][0]-1]>0 for z in secondary),primary_certificates=[{k:z[k] for k in ('role','base_index','repeat','T','best_singleton_label','best_singleton_logratio')} for z in primary],secondary_single_label_beam_cases=len(secondary),model_updates=0,CAL_FINAL_author_test_native_exposed=False)
dump(O/'metrics.json',metrics);dump(O/'summary.json',summary);dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(summary,flush=True)
