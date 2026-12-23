"""E164 independent full graph probabilities and interval upper bounds."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,subprocess,time,math
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import graph_probability,near
O=Path('results/E164/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E164_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_singleton_ctc','tests.test_null_posterior_diagnosis','tests.test_ctc_numpy','tests.test_ctc_prefix_beam'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 42 tests' in x.stderr
F=np.load('results/E163/v1/score_blocks.npz');old=[json.loads(s) for s in Path('results/E163/v1/outputs.jsonl').read_text().splitlines()];tasks=[z for z in old if z['mode']=='beam32'];outputs=[json.loads(s) for s in (O/'outputs.jsonl').read_text().splitlines()];probs=0;gapbounds=0;maxdiff=0;started=time.perf_counter()
assert len(outputs)<=512
for n,(z,prev) in enumerate(zip(outputs,tasks),1):
 for k in ('arm','role','base_index','base_key','repeat','T','family','amplitude'):assert z[k]==prev[k]
 base=F[z['base_key']];a=base if z['role']=='original_grid' else np.concatenate([base.copy() for _ in range(z['repeat'])]);empty=graph_probability(a,[]);expect=np.array([graph_probability(a,[k])-empty for k in range(1,30)]);d=float(np.max(np.abs(expect-z['singleton_log_ratios'])));assert d<=1e-8;maxdiff=max(maxdiff,d);probs+=30
 gaps=np.min(a[:,0,None]-a[:,1:],axis=0);assert np.array_equal(gaps,z['minimum_blank_gap_per_label']);blank=bool(np.all(a.argmax(axis=1)==0));assert z['all_frames_argmax_blank']==blank
 for k,g in enumerate(gaps):
  bound=z['uniform_gap_upper_bound_per_label'][k]
  if g<0:assert bound is None
  else:
   # Independent closed finite interval-length sum, not the ending-run recurrence.
   lengths=np.arange(1,len(a)+1,dtype=float);terms=np.log(len(a)-lengths+1)-g*lengths;peak=float(terms.max());v=peak+math.log(float(np.exp(terms-peak).sum()));assert abs(bound-v)<=1e-8 and expect[k]<=bound+1e-8;gapbounds+=1
 best=int(expect.argmax())+1;assert z['best_singleton_label']==best and abs(z['best_singleton_logratio']-expect[best-1])<1e-8 and z['singleton_beats_empty']==(expect[best-1]>0);assert z['E163_beam_labels']==prev['predicted_labels'] and z['E163_greedy_labels']==prev['greedy_labels']
 if len(prev['predicted_labels'])==1:assert abs(expect[prev['predicted_labels'][0]-1]-prev['selected_minus_empty_log_probability'])<1e-8
 if n%64==0:print(dict(verified_matrices=n,seconds=time.perf_counter()-started),flush=True)
assert len(outputs)==len(tasks)==512;metrics=load(O/'metrics.json');assert len(metrics)==8
for m in metrics:
 S=[z for z in outputs if (z['arm'],z['role'])==(m['arm'],m['role'])];assert m==dict(arm=m['arm'],role=m['role'],cases=len(S),singleton_certificate_cases=sum(z['singleton_beats_empty'] for z in S),certificate_despite_all_frames_blank=sum(z['singleton_beats_empty'] and z['all_frames_argmax_blank'] for z in S),beam_nonempty_without_singleton_certificate=sum(bool(z['E163_beam_labels']) and not z['singleton_beats_empty'] for z in S),beam_multiple_label_cases=sum(len(z['E163_beam_labels'])>1 for z in S))
primary=[z for z in outputs if z['arm']=='paired_varied' and z['all_frames_argmax_blank'] and z['singleton_beats_empty']];secondary=[z for z in outputs if z['arm']=='paired_varied' and len(z['E163_beam_labels'])==1];s=load(O/'summary.json');assert s['full_completed'] and s['matrices']==512 and s['singleton_ratios']==14848 and s['primary_pass']==bool(primary) and s['secondary_pass']==(bool(secondary) and all(z['singleton_log_ratios'][z['E163_beam_labels'][0]-1]>0 for z in secondary)) and s['secondary_single_label_beam_cases']==len(secondary);assert s['primary_certificates']==[{k:z[k] for k in ('role','base_index','repeat','T','best_singleton_label','best_singleton_logratio')} for z in primary];assert s['model_updates']==0 and not s['CAL_FINAL_author_test_native_exposed'];ex=load('data/metadata/E164_exposure.json');assert not ex['new_source_members'] and ex['model_updates']==0 and not ex['CAL_FINAL_author_test_native_exposed'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=42,matrices_verified=len(outputs),singleton_ratios_verified=14848,independent_graph_probabilities=probs,independent_interval_bounds=gapbounds,maximum_ratio_difference=maxdiff,metrics_verified=8,prior_unique_hash_checks=len(prior),CAL_FINAL_author_test_native_exposed=False));print(load(O/'validation.json'))
