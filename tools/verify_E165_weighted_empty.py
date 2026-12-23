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
O=Path('results/E165/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E165_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 79 tests' in x.stderr
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};rows={};groups={};manifest=load(O/'training_manifest.json');mm=[]
for source in ('fit01','fit02','fit03','fit04'):
 P=Path('results/E160/v1')/source;F=np.load(P/'features.npz');groups[source]=[]
 for c in load(P/'line_contract.json'):
  if not c['evaluation_ready']:continue
  key=f'{source}:{c["index"]:03d}';rows[key]=dict(X=F[c['feature_key']],target=[mapping[k] for k in c['target_codepoints']],role=source);groups[source].append(key);mm.append(dict(key=key,source=source,index=c['index'],feature_key=c['feature_key'],feature_source=(P/'features.npz').as_posix(),target_codepoints=c['target_codepoints'],T=len(rows[key]['X']),role='FIT'))
assert manifest==mm and len(rows)==92;donors={k:v[(i+1)%len(v)] for g,v in groups.items() for i,k in enumerate(v)};pre=load(O/'preflight.json');assert pre['cyclic_donors']==donors and pre['groups']==groups and pre['all_groups_retained_despite_E160_gate_failure'];ex=load('data/metadata/E165_exposure.json');assert ex['all92readyrows_retained'] and ex['E160_original_data_gate_remains_failed'] and not ex['CAL_FINAL_author_test_native_exposed'] and not ex['new_source_members']
rounds=load(O/'training_rounds.json');nround=len(rounds);last_round=600+nround;assert 1<=nround<=200;streams={}
for g,(source,keys) in enumerate(groups.items()):
 values=[]
 for cycle in range(math.ceil(8*last_round/len(keys))):values.extend(keys[int(i)] for i in np.random.default_rng(161003+10000*g+cycle).permutation(len(keys)))
 streams[source]=values[:8*last_round]
ledger=[json.loads(z) for z in (O/'empty_training_ledger.jsonl').read_text().splitlines()];assert len(ledger)==32*nround;counts=Counter(load('results/E162/v2/sample_counts.json'));families=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise')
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
assert sha(r['starting_checkpoint'])==r['starting_checkpoint_sha256'];archive=np.load(r['starting_checkpoint']);initial={'W1':archive['paired_varied_W1'],'W2':archive['paired_varied_W2']};arms=('paired_1','mispaired_1','paired_4','mispaired_4');parents={a:'paired_varied' if a.startswith('paired') else 'mispaired_varied' for a in arms};P={a:{k:archive[parents[a]+'_'+k].copy() for k in initial} for a in arms};mom={a:{k:archive[parents[a]+'_m_'+k].copy() for k in initial} for a in arms};vel={a:{k:archive[parents[a]+'_v_'+k].copy() for k in initial} for a in arms};steps={a:int(archive[parents[a]+'_steps']) for a in arms};assert all(v==38400 for v in steps.values());cps=load(O/'checkpoint_manifest.json');checked=0;featureaudits=0;maxdiff=0;started=time.perf_counter()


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
checkpoint(600)
for q in rounds:
 round=q['round'];assert round==rounds.index(q)+601;raw=[k for g in groups for k in streams[g][8*(round-1):8*round]];order=[raw[int(i)] for i in np.random.default_rng(161003+1000000+round).permutation(32)];assert q['source_order']==order;ls={a:{'real':[],'empty':[]} for a in arms};norms={a:[] for a in arms}
 for j,key in enumerate(order):
  n=32*(round-1)+j;row=rows[key];counts[key]+=1;T=len(row['X']);kind='white' if n%2==0 else families[((n//2)%12)//3];A=0 if n%2==0 else (8,24,64)[(n//2)%3];seed=None if n%2==0 else 161000+n;recipe=dict(T=T,family=kind,amplitude=A,seed=seed);gray=raster(T,kind,A,seed);assert ledger[n-19200]==dict(occurrence=n,key=key,recipe=recipe,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest());mix,_=features(gray,np.ones_like(gray,dtype=bool));white=np.zeros_like(row['X']);white[:,-1]=1
  if n%97==0:
   d=float(np.max(np.abs(mix-scalar_features(gray))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1
  for kind in ('real','empty'):
   X=row['X'] if kind=='real' else None
   for a,p in P.items():
    if kind=='empty':X=mix
    target=(row['target'] if a.startswith('paired') else rows[donors[key]]['target']) if kind=='real' else [];log,h,b=logits(X,p);loss,g=loss_gradient(log,target);normalizer=len(target) if target else len(X);coefficient=int(a[-1]) if kind=='empty' else 1;g=g/normalizer;G={'W1':np.dot(X.T,np.dot(g,p['W2'][:-1].T)*(1-h*h)),'W2':np.dot(b.T,g)};G={k:coefficient*v for k,v in G.items()};norm=math.sqrt(sum(float(np.sum(v*v)) for v in G.values()));ls[a][kind].append(coefficient*(loss/normalizer));norms[a].append(norm)
    if norm>5:G={k:v*(5/norm) for k,v in G.items()}
    steps[a]+=1;t=steps[a]
    for k,v in G.items():mom[a][k]=.9*mom[a][k]+.1*v;vel[a][k]=.999*vel[a][k]+.001*v*v;p[k]-=.01*(mom[a][k]/(1-.9**t))/(np.sqrt(vel[a][k]/(1-.999**t))+1e-8)
 assert q['steps_per_arm']==64*round==steps[arms[0]]
 for a in arms:
  near(q['online_preupdate_objective_mean'][a],{k:float(np.mean(v)) for k,v in ls[a].items()});assert abs(q['max_preclip_gradient_norm'][a]-max(norms[a]))<1e-8
 if round in [z['round'] for z in cps]:checkpoint(round);print(dict(replayed_round=round,seconds=time.perf_counter()-started),flush=True)
assert load(O/'sample_counts.json')==dict(counts)
freeze=load(O/'final_model_freeze.json');assert freeze['parent_checkpoint']==r['starting_checkpoint'] and freeze['parent_checkpoint_sha256']==r['starting_checkpoint_sha256'];assert freeze['model_path']==cps[-1]['path'] and freeze['model_sha256']==cps[-1]['sha256'] and freeze['completed_rounds']==last_round and freeze['weight_updates_finished'] and not freeze['CAL_FINAL_author_test_native_exposed'];nulls={}
for T in (40,80,160,320):
 for family in families:
  for A in (0,8,24,64):
   seed=156000+10000*T+100*families.index(family)+A;gray=raster(T,family,A,seed);X,_=features(gray,np.ones_like(gray,dtype=bool));d=float(np.max(np.abs(X-scalar_features(gray))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1;nulls[f'background:{T}:{family}:{A}']=dict(X=X,target=[],role='reused_letter_free_background')
prospective=load(O/'prospective_background_manifest.json');assert len(prospective)==16;freshhashes=set();allhashes={hashlib.sha256(raster(T,family,A,156000+10000*T+100*families.index(family)+A).tobytes()).hexdigest() for T in (40,80,160,320) for family in families for A in (0,8,24,64)}
for i,(T,A) in enumerate((T,A) for T in (40,80,160,320) for A in (0,8,24,64)):
 seed=165000+10000*T+A;gray=raster(T,'Gaussian_noise',A,seed);X,_=features(gray,np.ones_like(gray,dtype=bool));d=float(np.max(np.abs(X-scalar_features(gray))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1;rh=hashlib.sha256(gray.tobytes()).hexdigest();freshhashes.add(rh);assert prospective[i]==dict(T=T,amplitude=A,seed=seed,raster_sha256=rh,features_sha256=hashlib.sha256(X.tobytes()).hexdigest());nulls[f'prospective_Gaussian:{T}:{A}']=dict(X=X,target=[],role='prospective_Gaussian_background')
assert len(freshhashes-allhashes)==12
allrows={**rows,**nulls};outputs=[json.loads(z) for z in (O/'final_outputs.jsonl').read_text().splitlines()];expected=[(a,m,k) for a in arms for m in ('greedy','beam32') for k in allrows];assert [(z['arm'],z['mode'],z['index']) for z in outputs]==expected[:len(outputs)];probs=0;bounds=0
for n,z in enumerate(outputs,1):
 row=allrows[z['index']];log=logits(row['X'],P[z['arm']])[0];pred=[mapping[c] for c in z['predicted_codepoints']];assert z['role']==row['role'] and z['target_codepoints']==[alphabet[k] for k in row['target']] and z['target_length']==len(row['target']) and z['decoded_length']==len(pred) and z['edit_errors']==distance(row['target'],pred);assert abs(z['reference_CTC_loss']+graph_probability(log,row['target']))<1e-8 and abs(z['exact_selected_log_probability']-graph_probability(log,pred))<1e-8;probs+=2
 if z['mode']=='greedy':assert pred==greedy(log) and z['beam'] is None
 else:
  beam=prefix_beam(log,32);assert pred==beam['labels']==z['beam']['labels'] and abs(beam['stored_log_probability']-z['beam']['stored_log_probability'])<1e-8
  for h in z['beam']['hypotheses']:assert h['stored_log_probability']<=graph_probability(log,h['labels'])+1e-8;bounds+=1
 if n%172==0:print(dict(verified_outputs=n,total=len(outputs),seconds=time.perf_counter()-started),flush=True)
metrics=load(O/'metrics.json');assert len(metrics)==48
for m in metrics:near({k:v for k,v in m.items() if k not in ('arm','mode','role')},metric([z for z in outputs if (z['arm'],z['mode'],z['role'])==(m['arm'],m['mode'],m['role'])]))
def m(a,mode,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,mode,g))
full=last_round==800 and len(outputs)==1376;fit=full and all(m('paired_4','beam32',g)['CER']<=.5 and m('paired_4','beam32',g)['CER']<m('mispaired_4','beam32',g)['CER'] for g in groups);background_roles=('reused_letter_free_background','prospective_Gaussian_background');null=full and all(m('paired_4',mode,g)['nonempty_outputs']==0 for mode in ('greedy','beam32') for g in background_roles);macro=load(O/'macro_metrics.json');assert len(macro)==8
for q in macro:
 val=float(np.mean([m(q['arm'],q['mode'],g)['CER'] for g in groups])) if full else None
 if val is None:assert q['source_macro_CER'] is None
 else:assert abs(q['source_macro_CER']-val)<1e-12
source_macro={a:next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32') for a in arms};tradeoff=full and source_macro['paired_4']<=source_macro['paired_1']+.05;totals=load(O/'background_totals.json');assert len(totals)==8
for q in totals:
 assert q['nonempty_outputs']==sum(m(q['arm'],q['mode'],g)['nonempty_outputs'] for g in background_roles) and q['decoded_codepoints']==sum(m(q['arm'],q['mode'],g)['decoded_codepoints'] for g in background_roles)
secondary=full and next(z['nonempty_outputs'] for z in totals if z['arm']=='paired_4' and z['mode']=='beam32')<next(z['nonempty_outputs'] for z in totals if z['arm']=='paired_1' and z['mode']=='beam32');s=load(O/'summary.json');assert s['full_budget_completed']==full and s['completed_rounds']==last_round and s['updates_per_arm']==64*last_round and s['new_updates_per_arm']==64*nround and s['outputs']==len(outputs) and s['source_fit_prediction_pass']==fit and s['background_refusal_prediction_pass']==null and s['reading_tradeoff_prediction_pass']==tradeoff and s['primary_engineering_prediction_pass']==(fit and null and tradeoff) and s['secondary_null_improvement_pass']==secondary;assert s['balanced_sample_counts']=={g:sum(counts[k] for k in keys) for g,keys in groups.items()} and not s['CAL_FINAL_author_test_native_exposed'] and not s['source_glyph_truth_certified'] and s['training_only'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=79,replayed_updates=sum(steps.values())-153600,independently_reconstructed_sampling_rounds=nround,checkpoints_verified=checked,training_empty_rasters_verified=len(ledger),scalar_empty_feature_checks=featureaudits,maximum_scalar_feature_difference=maxdiff,prospective_new_nonwhite_rasters=len(freshhashes-allhashes),outputs_verified=len(outputs),metrics_verified=48,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,prior_unique_hash_checks=len(prior),CAL_FINAL_author_test_native_exposed=False));print(load(O/'validation.json'))
