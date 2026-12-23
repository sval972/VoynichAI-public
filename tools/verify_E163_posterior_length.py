"""Independent construction and graph-probability audit for E163."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,hashlib,subprocess,time,itertools
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import graph_probability,greedy,near
from src.imaging.ctc_prefix_beam import prefix_beam
O=Path('results/E163/v1');assert not (O/'validation.json').exists()
r=load('data/metadata/E163_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_null_posterior_diagnosis','tests.test_ctc_numpy','tests.test_ctc_prefix_beam','tests.test_background_controls','tests.test_nonlinear_ctc','tests.test_verified_checkpoint_io'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 54 tests' in x.stderr
arms=('paired_white','mispaired_white','paired_varied','mispaired_varied');families=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise')
archive=np.load('results/E162/v2/checkpoints/round_600.npz');saved=np.load(O/'score_blocks.npz');manifest=load(O/'score_manifest.json');blocks={};rasterhashes=set();maxdiff=0
for T in (40,80,160,320):
 for family in families:
  for A in (0,8,24,64):
   if family=='constant':v=np.full((32,2*T),255-A,dtype=float)
   elif family=='horizontal_ramp':v=np.tile(np.linspace(255-2*A,255,2*T),(32,1))
   elif family=='vertical_ramp':v=np.tile(np.linspace(255-2*A,255,32)[:,None],(1,2*T))
   else:v=np.random.default_rng(156000+10000*T+100*families.index(family)+A).normal(255-A,A,(32,2*T))
   gray=np.clip(np.rint(v),0,255).astype(np.uint8);rh=hashlib.sha256(gray.tobytes()).hexdigest();rasterhashes.add(rh);ink=1-gray[:,::-1].astype(float)/255;B=np.empty((T,8))
   for t in range(T):
    for band in range(8):B[t,band]=ink[4*band:4*band+4,2*t:2*t+2].mean()
   X=np.ones((T,41));X[:,:40]=0
   for t in range(T):
    for j,offset in enumerate(range(-2,3)):
     if 0<=t+offset<T:X[t,8*j:8*j+8]=B[t+offset]
   for arm in arms:
    key=f'{arm}__{T}__{family}__{A}';z=next(z for z in manifest if z['key']==key);assert z['index']==f'background:{T}:{family}:{A}' and z['arm']==arm and z['T']==T and z['family']==family and z['amplitude']==A and z['raster_sha256']==rh
    # Scalar feature reduction is independently implemented; original byte hash is
    # also checked against the original vectorized frontend below.
    from src.imaging.line_ctc_control import features
    original_X,_=features(gray,np.ones_like(gray,dtype=bool));assert np.max(np.abs(X-original_X))<=5e-15 and z['features_sha256']==hashlib.sha256(original_X.tobytes()).hexdigest()
    h=np.tanh(np.dot(X,archive[arm+'_W1']));log=np.dot(np.concatenate([h,np.ones((T,1))],axis=1),archive[arm+'_W2']);d=float(np.max(np.abs(log-saved[key])));assert d<=1e-11;maxdiff=max(maxdiff,d);assert z['scores_sha256']==hashlib.sha256(saved[key].tobytes()).hexdigest();blocks[key]=saved[key]
assert len(manifest)==len(saved.files)==256 and len(rasterhashes)==52
outputs=[json.loads(s) for s in (O/'outputs.jsonl').read_text().splitlines()];expected=[]
for arm in arms:
 for mode in ('greedy','beam32'):
  for z in manifest:
   if z['arm']==arm:expected.append((arm,mode,'original_grid',z['key'],1))
  for z in manifest:
   if z['arm']==arm and z['T']==40:
    for repeat in (1,2,4,8):expected.append((arm,mode,'score_repetition',z['key'],repeat))
assert [(z['arm'],z['mode'],z['role'],z['base_key'],z['repeat']) for z in outputs]==expected[:len(outputs)]
old=[json.loads(s) for s in Path('results/E162/v2/final_outputs.jsonl').read_text().splitlines()];old={(z['arm'],z['mode'],z['index']):z for z in old if z['role']=='letter_free_background'};alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];probs=0;bounds=0;invariants=0;started=time.perf_counter()
for n,z in enumerate(outputs,1):
 base=blocks[z['base_key']];a=base if z['role']=='original_grid' else np.concatenate([base.copy() for _ in range(z['repeat'])]);T,C=a.shape;top=a.max(axis=1,keepdims=True);lp=a-top-np.log(np.exp(a-top).sum(axis=1,keepdims=True));empty=float(lp[:,0].sum());path=a.argmax(axis=1);N=int((path!=0).sum());R=int(sum(path[t]!=0 and path[t]==path[t-1] for t in range(1,T)));g=greedy(a)
 assert z['T']==T and z['C']==C and z['nonblank_argmax_frames']==N and z['neighboring_equal_nonblank_frames']==R and z['all_frames_argmax_blank']==(N==0) and z['greedy_labels']==g and len(g)==N-R
 assert abs(z['empty_log_probability']-empty)<1e-8 and abs(graph_probability(a,[])-empty)<1e-8;selected=graph_probability(a,z['predicted_labels']);assert z['decoded_length']==len(z['predicted_labels']) and abs(z['exact_selected_log_probability']-selected)<1e-8 and abs(z['selected_minus_empty_log_probability']-(selected-empty))<1e-8;probs+=2
 if z['mode']=='greedy':assert z['predicted_labels']==g and z['beam'] is None
 else:
  beam=prefix_beam(a,32);assert z['predicted_labels']==beam['labels']==z['beam']['labels'] and abs(beam['stored_log_probability']-z['beam']['stored_log_probability'])<1e-8
  for item in z['beam']['hypotheses']:assert item['stored_log_probability']<=graph_probability(a,item['labels'])+1e-8;bounds+=1
 if z['role']=='original_grid':
  prev=old[(z['arm'],z['mode'],z['base_index'])];assert prev['predicted_codepoints']==[alphabet[k] for k in z['predicted_labels']] and abs(prev['exact_selected_log_probability']-selected)<1e-8
 else:
  btop=base.max(axis=1,keepdims=True);blp=base-btop-np.log(np.exp(base-btop).sum(axis=1,keepdims=True));assert abs(empty-z['repeat']*float(blp[:,0].sum()))<1e-8 and np.array_equal(path,np.tile(base.argmax(axis=1),z['repeat']));invariants+=1
 if n%128==0:print(dict(verified_outputs=n,seconds=time.perf_counter()-started),flush=True)
metrics=load(O/'metrics.json');assert len(metrics)==16
for q in metrics:
 S=[z for z in outputs if (z['arm'],z['mode'],z['role'])==(q['arm'],q['mode'],q['role'])];assert q['cases']==len(S) and q['nonempty_outputs']==sum(z['decoded_length']>0 for z in S) and q['decoded_labels']==sum(z['decoded_length'] for z in S) and q['nonempty_despite_all_frames_blank']==sum(z['decoded_length']>0 and z['all_frames_argmax_blank'] for z in S)
full=len(outputs)==1024;original=[z for z in outputs if (z['arm'],z['mode'],z['role'])==('paired_varied','beam32','original_grid') and z['decoded_length']>0];repeated=[z for z in outputs if (z['arm'],z['mode'],z['role'])==('paired_varied','beam32','score_repetition') and z['repeat']>1 and not z['greedy_labels'] and z['decoded_length']>0];s=load(O/'summary.json');assert s['full_completed']==full and s['outputs']==len(outputs) and s['extracted_blocks']==256 and s['prediction1_pass']==(full and bool(original) and all(z['selected_minus_empty_log_probability']>0 for z in original)) and s['prediction2_pass']==(full and bool(repeated)) and s['model_updates']==0 and not s['CAL_FINAL_author_test_native_exposed']
for field,items in [('original_paired_varied_nonempty',original),('repeated_paired_varied_beam_only',repeated)]:
 assert len(s[field])==len(items)
 for subset,item in zip(s[field],items):near(subset,{k:item[k] for k in subset})
ex=load('data/metadata/E163_exposure.json');assert ex['model_updates']==0 and not ex['new_source_members'] and not ex['CAL_FINAL_author_test_native_exposed'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=54,score_blocks_checked=256,unique_original_rasters=52,maximum_scalar_emission_difference=maxdiff,outputs_verified=len(outputs),original_E162_outputs_matched=len(old),repetition_invariants_checked=invariants,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,metrics_verified=16,prior_unique_hash_checks=len(prior),CAL_FINAL_author_test_native_exposed=False));print(load(O/'validation.json'))
