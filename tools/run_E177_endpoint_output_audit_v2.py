from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,math,time,subprocess
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import distance,greedy,graph_probability,metric,near
from src.imaging.export_prefix_beam32 import prefix_beam_export32 as prefix_beam
O=Path('results/E177/v1');Q=Path('results/E177/v2');r=load('data/metadata/E177_output_audit_v2.json');assert not (Q/'validation.json').exists()
for p,h in r['frozen_files'].items():assert sha(p)==h,p
old=load('data/metadata/E177_preregistration.json');x=subprocess.run([sys.executable,'-m','unittest',*old['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 157 tests' in x.stderr
v=load('results/E183/v2/validation.json');assert v['status']=='pass' and v['matrices_bit_exact_reconstructed']==1088 and not v['original_E177_validation_pass_exists'];assert not (O/'validation.json').exists()
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f,39,58];mapping={c:k for k,c in enumerate(alphabet) if c is not None};arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');groups={};allrows={};manifest=load(O/'training_manifest.json')
for m in manifest:
 key=m['key'];g=m['source'];groups.setdefault(g,[]).append(key);allrows[key]=dict(target=[mapping[c] for c in m['target_codepoints']],role=g,subset=m['subset'])
N=len(allrows);assert N==176;logcache={};M=load('results/E183/v2/matrix_manifest.json')
for z in M:
 with np.load(z['path']) as f:logcache[z['arm'],z['index']]=f['vector'].copy()
 if z['index'] not in allrows:allrows[z['index']]=dict(target=[],role=z['role'],subset='background')
assert len(allrows)==272 and len(logcache)==1088
outputs=[json.loads(line) for line in (O/'final_outputs.jsonl').read_text(encoding='utf-8').splitlines()];assert [(z['arm'],z['mode'],z['index']) for z in outputs]==[(a,m,k) for a in arms for m in ('greedy','beam32') for k in allrows] and len(outputs)==2176
probs=bounds=0;started=time.perf_counter();last_round=600;steps={a:38400 for a in arms};counts=load(O/'sample_counts.json')
for n,z in enumerate(outputs,1):
 row=allrows[z['index']];log=logcache[z['arm'],z['index']];pred=[mapping[c] for c in z['predicted_codepoints']];assert z['subset']==row['subset'] and z['role']==row['role'] and z['target_codepoints']==[alphabet[k] for k in row['target']] and z['target_length']==len(row['target']) and z['decoded_length']==len(pred) and z['edit_errors']==distance(row['target'],pred);assert abs(z['reference_CTC_loss']+graph_probability(log,row['target']))<1e-8 and abs(z['exact_selected_log_probability']-graph_probability(log,pred))<1e-8;probs+=2
 if z['mode']=='greedy':assert pred==greedy(log) and z['beam'] is None
 else:
  beam=prefix_beam(log,32);assert pred==beam['labels']==z['beam']['labels'] and abs(beam['stored_log_probability']-z['beam']['stored_log_probability'])<1e-8
  for h in z['beam']['hypotheses']:assert h['stored_log_probability']<=graph_probability(log,h['labels'])+1e-8;bounds+=1
 if n%172==0:print(dict(verified_outputs=n,total=len(outputs),seconds=time.perf_counter()-started),flush=True)
metrics=load(O/'metrics.json');assert len(metrics)==56
for m in metrics:near({k:v for k,v in m.items() if k not in ('arm','mode','role')},metric([z for z in outputs if (z['arm'],z['mode'],z['role'])==(m['arm'],m['mode'],m['role'])]))
def m(a,mode,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,mode,g))
full=last_round==600 and len(outputs)==8*(N+96);fit=full and all(m('paired_'+kind,'beam32',g)['CER']<=.5 for kind in ('coarse','fine') for g in groups);background_roles=('reused_letter_free_background','reused_E172_Gaussian_background','prospective_Gaussian_background');null=full and all(m('paired_'+kind,mode,g)['nonempty_outputs']==0 for kind in ('coarse','fine') for mode in ('greedy','beam32') for g in background_roles);macro=load(O/'macro_metrics.json');assert len(macro)==8
for q in macro:
 val=float(np.mean([m(q['arm'],q['mode'],g)['CER'] for g in groups])) if full else None
 if val is None:assert q['source_macro_CER'] is None
 else:assert abs(q['source_macro_CER']-val)<1e-12
source_macro={a:next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32') for a in arms};practice=full and all(m('paired_'+kind,'beam32',g)['CER']<m('mispaired_'+kind,'beam32',g)['CER'] for kind in ('coarse','fine') for g in groups);totals=load(O/'background_totals.json');assert len(totals)==8
for q in totals:assert q['nonempty_outputs']==sum(m(q['arm'],q['mode'],g)['nonempty_outputs'] for g in background_roles) and q['decoded_codepoints']==sum(m(q['arm'],q['mode'],g)['decoded_codepoints'] for g in background_roles)
subset_metrics=load(O/'subset_metrics.json');assert len(subset_metrics)==64
for z in subset_metrics:near({k:v for k,v in z.items() if k not in ('arm','mode','role','subset')},metric([x for x in outputs if (x['arm'],x['mode'],x['role'],x['subset'])==(z['arm'],z['mode'],z['role'],z['subset'])]))
historical=load('results/E172/v1/macro_metrics.json');historicalpass=full and all(source_macro['paired_'+kind]<next(z['source_macro_CER'] for z in historical if z['arm']=='paired_'+kind and z['mode']=='beam32') for kind in ('coarse','fine'));assert load(O/'historical_comparator.json')==dict(both_paired_macro_CER_lower=historicalpass,matched_budget_not_pure_architecture_causal_comparison=True,reference='results/E172/v1/macro_metrics.json')
s=load(O/'summary.json');assert s['historical_comparator_prediction_pass']==historicalpass and s['recurrent_parameter_counts']=={'coarse':4688,'fine':4748} and s['architecture_dated_before_CAL'];assert s['original_ready_rows']==92 and s['new_ready_rows']==N-92 and s['total_ready_rows']==N and s['literal_alphabet_classes']==32;assert s['full_budget_completed']==full and s['completed_rounds']==last_round and s['updates_per_arm']==64*last_round and s['total_updates']==sum(steps.values()) and s['outputs']==len(outputs) and s['primary_practice_prediction_pass']==practice and s['source_fit_prediction_pass']==fit and s['background_refusal_prediction_pass']==null and s['primary_engineering_prediction_pass']==(practice and fit and null);assert s['balanced_sample_counts']=={g:sum(counts[k] for k in keys) for g,keys in groups.items()} and not s['CAL_source_CONTENT_or_pixels_parsed'] and not s['FINAL_unselected_author_test_native_exposed'] and not s['source_glyph_truth_certified'] and not s['source_labels_changed'] and s['training_only'];
prior=prior_checks();summary=load('results/E183/v2/summary.json');assert summary['original_scalar_gate_failures']==5 and not summary['original_E177_gate_changed'];dump(Q/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),scope='Fixed endpoint output replay, independent graph scores and metric reconstruction only; original whole-experiment scalar predicate remains failed',original_E177_gate_pass=False,original_E177_validation_pass_exists=False,original_scalar_gate_failures=5,E183_verified_matrices_reused=1088,fixture_tests=157,outputs_verified=len(outputs),metrics_verified=56,subset_metrics_verified=64,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,original_training_replay_evidence_preserved_not_rerun=True,prior_unique_hash_checks=len(prior),CAL_FINAL_native_content_parsed=False,model_fitting=False,seconds=time.perf_counter()-started));print(load(Q/'validation.json'))
