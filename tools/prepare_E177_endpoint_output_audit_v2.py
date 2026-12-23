from pathlib import Path
s=Path('tools/verify_E177_recurrent_FIT.py').read_text(encoding='utf-8-sig');tail=s[s.index('for n,z in enumerate(outputs,1):'):s.index("prior=prior_checks();dump(O/'validation.json'")]
header='''from pathlib import Path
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
'''
footer='''
prior=prior_checks();summary=load('results/E183/v2/summary.json');assert summary['original_scalar_gate_failures']==5 and not summary['original_E177_gate_changed'];dump(Q/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),scope='Fixed endpoint output replay, independent graph scores and metric reconstruction only; original whole-experiment scalar predicate remains failed',original_E177_gate_pass=False,original_E177_validation_pass_exists=False,original_scalar_gate_failures=5,E183_verified_matrices_reused=1088,fixture_tests=157,outputs_verified=len(outputs),metrics_verified=56,subset_metrics_verified=64,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,original_training_replay_evidence_preserved_not_rerun=True,prior_unique_hash_checks=len(prior),CAL_FINAL_native_content_parsed=False,model_fitting=False,seconds=time.perf_counter()-started));print(load(Q/'validation.json'))
'''
p=Path('tools/run_E177_endpoint_output_audit_v2.py');assert not p.exists();p.write_text(header+tail+footer,encoding='utf-8')
