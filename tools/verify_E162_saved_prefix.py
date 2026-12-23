from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,math,json,hashlib,subprocess,time
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import distance,greedy,graph_probability,metric,near
from src.imaging.ctc_numpy import loss_gradient
from src.imaging.ctc_prefix_beam import prefix_beam
from src.imaging.line_ctc_control import features
O=Path('results/E162/v1');r=load('data/metadata/E162_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_ctc_checkpoint_state','tests.test_balanced_fit','tests.test_nonlinear_ctc','tests.test_ctc_numpy','tests.test_ctc_prefix_beam','tests.test_background_controls','tests.test_line_ctc_control'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 70 tests' in x.stderr
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};rows={};groups={};manifest=load(O/'training_manifest.json');mm=[]
for source in ('fit01','fit02','fit03','fit04'):
 P=Path('results/E160/v1')/source;F=np.load(P/'features.npz');groups[source]=[]
 for c in load(P/'line_contract.json'):
  if not c['evaluation_ready']:continue
  key=f'{source}:{c["index"]:03d}';rows[key]=dict(X=F[c['feature_key']],target=[mapping[k] for k in c['target_codepoints']],role=source);groups[source].append(key);mm.append(dict(key=key,source=source,index=c['index'],feature_key=c['feature_key'],feature_source=(P/'features.npz').as_posix(),target_codepoints=c['target_codepoints'],T=len(rows[key]['X']),role='FIT'))
assert manifest==mm and len(rows)==92;donors={k:v[(i+1)%len(v)] for g,v in groups.items() for i,k in enumerate(v)};pre=load(O/'preflight.json');assert pre['cyclic_donors']==donors and pre['groups']==groups and pre['all_groups_retained_despite_E160_gate_failure'];ex=load('data/metadata/E162_exposure.json');assert ex['all92readyrows_retained'] and ex['E160_original_data_gate_remains_failed'] and not ex['CAL_FINAL_author_test_native_exposed'] and not ex['new_source_members']
rounds=load(O/'training_rounds.json');nround=len(rounds);last_round=200+nround;assert nround==220 and last_round==420;streams={}
for g,(source,keys) in enumerate(groups.items()):
 values=[]
 for cycle in range(math.ceil(8*440/len(keys))):values.extend(keys[int(i)] for i in np.random.default_rng(161003+10000*g+cycle).permutation(len(keys)))
 streams[source]=values[:8*440]
ledger=[json.loads(z) for z in (O/'empty_training_ledger.jsonl').read_text().splitlines()];assert len(ledger)==32*240;counts=Counter(load('results/E161/v1/sample_counts.json'));families=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise')
def raster(T,family,A,seed):
 shape=(32,2*T)
 if family=='white':v=np.full(shape,255.)
 elif family=='constant':v=np.full(shape,255-A,dtype=float)
 elif family=='horizontal_ramp':v=np.tile(np.linspace(255-2*A,255,2*T),(32,1))
 elif family=='vertical_ramp':v=np.tile(np.linspace(255-2*A,255,32)[:,None],(1,2*T))
 else:v=np.random.default_rng(seed).normal(255-A,A,shape)
 return np.clip(np.rint(v),0,255).astype(np.uint8)

def scalar_features(gray):
 T=gray.shape[1]//2;ink=1-gray[:,::-1].astype(float)/255;B=np.empty((T,8))
 for t in range(T):
  for band in range(8):B[t,band]=ink[4*band:4*band+4,2*t:2*t+2].mean()
 X=np.ones((T,41));X[:,:40]=0
 for t in range(T):
  for j,offset in enumerate(range(-2,3)):
   if 0<=t+offset<T:X[t,8*j:8*j+8]=B[t+offset]
 return X
assert sha(r['starting_checkpoint'])==r['starting_checkpoint_sha256'];archive=np.load(r['starting_checkpoint']);initial={'W1':archive['paired_white_W1'],'W2':archive['paired_white_W2']};arms=('paired_white','mispaired_white','paired_varied','mispaired_varied');P={a:{k:archive[a+'_'+k].copy() for k in initial} for a in arms};mom={a:{k:archive[a+'_m_'+k].copy() for k in initial} for a in arms};vel={a:{k:archive[a+'_v_'+k].copy() for k in initial} for a in arms};steps={a:int(archive[a+'_steps']) for a in arms};assert all(v==12800 for v in steps.values());cps=load(O/'checkpoint_manifest.json');checked=0;featureaudits=0;maxdiff=0;started=time.perf_counter()

def logits(X,p):
 h=np.tanh(np.dot(X,p['W1']));b=np.concatenate((h,np.ones((len(h),1))),axis=1);return np.dot(b,p['W2']),h,b

def checkpoint(k):
 global checked
 rec=next(z for z in cps if z['round']==k);assert sha(rec['path'])==rec['sha256'];F=np.load(rec['path'])
 for a in arms:
  assert int(F[a+'_steps'])==steps[a]==rec['steps_per_arm']
  for name in initial:
   for prefix,source in [('',P),('_m',mom),('_v',vel)]:assert np.allclose(F[a+prefix+'_'+name],source[a][name],rtol=1e-10,atol=1e-10),(k,a,name,prefix)
 checked+=1
checkpoint(200)
for q in rounds:
 round=q['round'];assert round==rounds.index(q)+201;raw=[k for g in groups for k in streams[g][8*(round-1):8*round]];order=[raw[int(i)] for i in np.random.default_rng(161003+1000000+round).permutation(32)];assert q['source_order']==order;ls={a:{'real':[],'empty':[]} for a in arms};norms={a:[] for a in arms}
 for j,key in enumerate(order):
  n=32*(round-1)+j;row=rows[key];counts[key]+=1;T=len(row['X']);kind='white' if n%2==0 else families[((n//2)%12)//3];A=0 if n%2==0 else (8,24,64)[(n//2)%3];seed=None if n%2==0 else 161000+n;recipe=dict(T=T,family=kind,amplitude=A,seed=seed);gray=raster(T,kind,A,seed);assert ledger[n-6400]==dict(occurrence=n,key=key,recipe=recipe,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest());mix,_=features(gray,np.ones_like(gray,dtype=bool));white=np.zeros_like(row['X']);white[:,-1]=1
  if n%97==0:
   d=float(np.max(np.abs(mix-scalar_features(gray))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1
  for kind in ('real','empty'):
   X=row['X'] if kind=='real' else None
   for a,p in P.items():
    if kind=='empty':X=mix if a.endswith('varied') else white
    target=(row['target'] if a.startswith('paired') else rows[donors[key]]['target']) if kind=='real' else [];log,h,b=logits(X,p);loss,g=loss_gradient(log,target);normalizer=len(target) if target else len(X);g=g/normalizer;G={'W1':np.dot(X.T,np.dot(g,p['W2'][:-1].T)*(1-h*h)),'W2':np.dot(b.T,g)};norm=math.sqrt(sum(float(np.sum(v*v)) for v in G.values()));ls[a][kind].append(loss/normalizer);norms[a].append(norm)
    if norm>5:G={k:v*(5/norm) for k,v in G.items()}
    steps[a]+=1;t=steps[a]
    for k,v in G.items():mom[a][k]=.9*mom[a][k]+.1*v;vel[a][k]=.999*vel[a][k]+.001*v*v;p[k]-=.01*(mom[a][k]/(1-.9**t))/(np.sqrt(vel[a][k]/(1-.999**t))+1e-8)
 assert q['steps_per_arm']==64*round==steps[arms[0]]
 for a in arms:
  near(q['online_preupdate_objective_mean'][a],{k:float(np.mean(v)) for k,v in ls[a].items()});assert abs(q['max_preclip_gradient_norm'][a]-max(norms[a]))<1e-8
 if round in [z['round'] for z in cps]:checkpoint(round);print(dict(replayed_round=round,seconds=time.perf_counter()-started),flush=True)
assert load(O/'sample_counts.json')==dict(counts)
for round in range(421,441):
 raw=[k for g in groups for k in streams[g][8*(round-1):8*round]];order=[raw[int(i)] for i in np.random.default_rng(161003+1000000+round).permutation(32)]
 for j,key in enumerate(order):
  n=32*(round-1)+j;T=len(rows[key]['X']);family='white' if n%2==0 else families[((n//2)%12)//3];A=0 if n%2==0 else (8,24,64)[(n//2)%3];seed=None if n%2==0 else 161000+n;gray=raster(T,family,A,seed);assert ledger[n-6400]==dict(occurrence=n,key=key,recipe=dict(T=T,family=family,amplitude=A,seed=seed),raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest())
assert not (O/'final_model_freeze.json').exists() and not (O/'final_outputs.jsonl').exists();prior=prior_checks();dump(O/'partial_validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=70,replayed_new_updates=sum(steps.values())-51200,independently_reconstructed_saved_rounds=nround,last_verified_round=420,checkpoints_verified=checked,training_empty_raster_hashes_verified=len(ledger),uncheckpointed_rounds_not_weight_certified=20,scalar_empty_feature_checks=featureaudits,maximum_scalar_feature_difference=maxdiff,prior_unique_hash_checks=len(prior),original_full_budget_completed=False,original_primary_cannot_pass=True,no_final_evaluation=True,failed_round440_archive_preserved=True,CAL_FINAL_author_test_native_exposed=False));print(load(O/'partial_validation.json'))
