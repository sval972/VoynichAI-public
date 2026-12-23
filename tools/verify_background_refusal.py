from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,json,subprocess,hashlib
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import greedy,graph_probability,metric,near
from src.imaging.ctc_prefix_beam import prefix_beam
O=Path('results/E156/v1');r=load('data/metadata/E156_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_background_controls','tests.test_line_ctc_control','tests.test_nonlinear_ctc','tests.test_ctc_prefix_beam'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 42 tests' in x.stderr
families=['constant','horizontal_ramp','vertical_ramp','Gaussian_noise'];recipes=load(O/'recipes.json');F=np.load(O/'features.npz');expected=[(T,f,A) for T in (40,80,160,320) for f in families for A in (0,8,24,64)];assert [(z['T'],z['family'],z['amplitude']) for z in recipes]==expected;rows={};maxfeature=0;pixels=0
for rec in recipes:
 T,f,A=rec['T'],rec['family'],rec['amplitude'];shape=(32,2*T)
 if f=='constant':gray=np.ones(shape)*(255-A)
 elif f=='horizontal_ramp':gray=np.repeat(np.linspace(255-2*A,255,2*T)[None,:],32,axis=0)
 elif f=='vertical_ramp':gray=np.repeat(np.linspace(255-2*A,255,32)[:,None],2*T,axis=1)
 else:
  seed=156000+10000*T+100*families.index(f)+A;gray=np.random.default_rng(seed).normal(255-A,A,shape);assert rec['noise_seed']==seed
 gray=np.minimum(255,np.maximum(0,np.rint(gray))).astype(np.uint8);stored=np.asarray(Image.open(rec['PNG']));assert np.array_equal(stored,gray) and sha(rec['PNG'])==rec['PNG_sha256'] and hashlib.sha256(gray.tobytes()).hexdigest()==rec['pixel_sha256'] and rec['minimum']==int(gray.min()) and rec['maximum']==int(gray.max()) and rec['mean']==float(gray.mean()) and rec['no_writing_inserted'] and rec['software_white']==(A==0);pixels+=gray.size
 # Source shape equals target height/width: bilinear resize is an identity; only RTL flip changes pixels.
 ink=1-gray[:,::-1].astype(float)/255;base=np.zeros((T,8))
 for t in range(T):
  for band in range(8):base[t,band]=ink[4*band:4*band+4,2*t:2*t+2].mean()
 X=np.ones((T,41));X[:,:40]=0
 for t in range(T):
  for j,offset in enumerate(range(-2,3)):
   if 0<=t+offset<T:X[t,8*j:8*j+8]=base[t+offset]
 diff=float(np.max(np.abs(F[rec['index']]-X)));assert diff<=5e-15;maxfeature=max(maxfeature,diff);rows[rec['index']]=F[rec['index']]
assert set(F.files)==set(rows);model=np.load(r['model_path']);alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};outputs=[json.loads(s) for s in (O/'outputs.jsonl').read_text(encoding='utf-8').splitlines()];assert [(z['arm'],z['mode'],z['index']) for z in outputs]==[(arm,mode,index) for arm in ('paired','mispaired') for mode in ('greedy','beam32') for index in rows][:len(outputs)];old={}
for line in Path('results/E153/v1/final_outputs.jsonl').read_text(encoding='utf-8').splitlines():
 z=json.loads(line)
 if z['role']=='software_blank':old[z['arm'],z['mode'],int(z['index'].split('T')[1])]=z
probchecks=0;bounds=0;whites=0
for n,out in enumerate(outputs):
 rec=next(z for z in recipes if z['index']==out['index']);assert (out['T'],out['family'],out['amplitude'])==(rec['T'],rec['family'],rec['amplitude']);X=rows[out['index']];hidden=np.tanh(X@model[out['arm']+'_W1']);logits=np.column_stack([hidden,np.ones(len(hidden))])@model[out['arm']+'_W2'];pred=[mapping[c] for c in out['predicted_codepoints']];assert out['target_codepoints']==[] and out['target_length']==0 and out['edit_errors']==out['decoded_length']==len(pred) and out['role']=='constructed_background';assert abs(out['reference_CTC_loss']+graph_probability(logits,[]))<1e-8 and abs(out['exact_selected_log_probability']-graph_probability(logits,pred))<1e-8;probchecks+=2
 if out['mode']=='greedy':assert pred==greedy(logits) and out['beam'] is None
 else:
  beam=prefix_beam(logits,32);assert beam['labels']==pred==out['beam']['labels'] and abs(beam['stored_log_probability']-out['beam']['stored_log_probability'])<1e-8
  for h in out['beam']['hypotheses']:assert h['stored_log_probability']<=graph_probability(logits,h['labels'])+1e-8;bounds+=1
 if out['amplitude']==0:previous=old[out['arm'],out['mode'],out['T']];assert previous['predicted_codepoints']==out['predicted_codepoints'] and abs(previous['reference_CTC_loss']-out['reference_CTC_loss'])<1e-8;whites+=1
 if (n+1)%64==0:print(dict(verified_outputs=n+1,total=len(outputs)),flush=True)
metrics=load(O/'metrics.json');strata=load(O/'strata.json');assert len(metrics)==4 and len(strata)==64
for m in metrics:near({k:v for k,v in m.items() if k not in ('arm','mode')},metric([z for z in outputs if (z['arm'],z['mode'])==(m['arm'],m['mode'])]))
for m in strata:near({k:v for k,v in m.items() if k not in ('arm','mode','family','amplitude')},metric([z for z in outputs if (z['arm'],z['mode'],z['family'],z['amplitude'])==(m['arm'],m['mode'],m['family'],m['amplitude'])]))
s=load(O/'summary.json');full=len(outputs)==256;pair=[m for m in metrics if m['arm']=='paired'];primary=full and all(m['lines']==64 and m['nonempty_outputs']==0 for m in pair);assert s['rasters']==64 and s['unique_pixel_hashes']==len({z['pixel_sha256'] for z in recipes}) and s['deliberate_white_cases']==16 and s['white_nonempty_outputs']==sum(z['decoded_length']>0 for z in outputs if z['amplitude']==0) and s['full_budget_completed']==full and s['primary_refusal_prediction_pass']==primary and not s['model_refitted'] and not s['new_native_data'];assert r['frozen_utc']<load(O/'execution.json')['created_utc'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=42,rasters_independently_reconstructed=64,raster_pixels=pixels,features_verified=64,maximum_independent_feature_difference=maxfeature,outputs_verified=len(outputs),metric_aggregates=4,strata_aggregates=64,independent_forward_graph_probabilities=probchecks,pruned_hypothesis_bounds_checked=bounds,white_outputs_identical_to_prior=whites,prior_unique_hash_checks=len(prior),model_refitted=False,new_native_data=False,exploratory=True));print(load(O/'validation.json'))
