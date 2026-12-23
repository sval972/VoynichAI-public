from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,math,json,hashlib,subprocess,time,builtins
from collections import Counter
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import distance,greedy,graph_probability,metric,near
from src.imaging.ctc_numpy import loss_gradient
from src.imaging.ctc_prefix_beam import prefix_beam
from src.imaging.line_ctc_control import features
from src.imaging.finer_bands import finer_features
from PIL import Image
O=Path('results/E169/v2');assert not (O/'resumed_prefix_validation.json').exists();r=load('data/metadata/E169_preregistration_v2.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 96 tests' in x.stderr
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};rows={};groups={};manifest=load(O/'training_manifest.json');mm=[];feature_archive=np.load(O/'features.npz');sourcefeatures=0;maxsource=0

def scalar_source(gray,mask,bands):
 a=gray.copy();a[~mask]=255;h,w=a.shape;width=max(1,builtins.round(w*32/h));view=np.array(Image.fromarray(a).resize((width,32),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT));ink=1-view.astype(float)/255
 if width%2:ink=np.pad(ink,((0,0),(0,1)))
 T=ink.shape[1]//2;B=np.empty((T,bands));step=32//bands
 for t in range(T):
  for band in range(bands):B[t,band]=ink[step*band:step*(band+1),2*t:2*t+2].mean()
 X=np.ones((T,5*bands+1));X[:,:-1]=0
 for t in range(T):
  for j,offset in enumerate(range(-2,3)):
   if 0<=t+offset<T:X[t,bands*j:bands*j+bands]=B[t+offset]
 return X,view

for source in load('results/E160/v1/acquired_sources.json'):
 group=source['source_id'];assert source['role']=='FIT';folder=Path('results/E160/v1')/group;old=np.load(folder/'features.npz');groups[group]=[]
 with Image.open(source['JPEG']['path']) as image:
  for c in load(folder/'line_contract.json'):
   if not c['evaluation_ready']:continue
   key=f'{group}:{c["index"]:03d}';gray=np.array(image.crop(c['source_raster_box']).convert('L'));mask=np.array(Image.open(c['mask_path']))==255;fkeys={kind:group+'__'+f'{c["index"]:03d}'+'__'+kind for kind in ('coarse','fine')};X={kind:feature_archive[fkeys[kind]] for kind in fkeys}
   for kind,bands in (('coarse',8),('fine',16)):
    expected,view=scalar_source(gray,mask,bands);d=float(np.max(np.abs(X[kind]-expected)));assert d<=5e-15;maxsource=max(maxsource,d);sourcefeatures+=1
   assert np.array_equal(X['coarse'],old[c['feature_key']]);recovered=np.ones_like(X['coarse'])
   for t in range(len(recovered)):
    for j in range(5):
     for band in range(8):recovered[t,8*j+band]=(X['fine'][t,16*j+2*band]+X['fine'][t,16*j+2*band+1])/2
   assert np.max(np.abs(recovered-X['coarse']))<=5e-15;rows[key]=dict(X=X,target=[mapping[k] for k in c['target_codepoints']],role=group);groups[group].append(key);mm.append(dict(key=key,source=group,index=c['index'],feature_keys=fkeys,target_codepoints=c['target_codepoints'],T=len(X['coarse']),role='FIT',source_box=c['source_raster_box'],source_view_sha256=hashlib.sha256(view.tobytes()).hexdigest()))
assert manifest==mm and len(rows)==92 and sourcefeatures==184 and len(feature_archive.files)==184;donors={k:v[(i+1)%len(v)] for g,v in groups.items() for i,k in enumerate(v)};pre=load(O/'preflight.json');assert pre['cyclic_donors']==donors and pre['groups']==groups and pre['all_groups_retained_despite_E160_gate_failure'] and pre['parameter_counts']=={'coarse':4574,'fine':4581} and not pre['source_labels_changed'];ex=load('data/metadata/E169_exposure.json');assert ex['all92readyrows_retained'] and ex['E160_original_data_gate_remains_failed'] and not ex['CAL_source_CONTENT_or_pixels_parsed'] and not ex['FINAL_unselected_author_test_native_exposed'] and not ex['new_source_members'] and not ex['source_labels_changed']
rounds=load(O/'training_rounds.json');nround=len(rounds);last_round=140+nround;assert 1<=nround<=460;streams={}
for g,(source,keys) in enumerate(groups.items()):
 values=[]
 for cycle in range(math.ceil(8*last_round/len(keys))):values.extend(keys[int(i)] for i in np.random.default_rng(161003+10000*g+cycle).permutation(len(keys)))
 streams[source]=values[:8*last_round]
ledger=[json.loads(z) for z in (O/'empty_training_ledger.jsonl').read_text().splitlines()];assert len(ledger)==32*nround;counts=Counter(load('results/E169/v1/sample_counts.json'));families=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise')
def raster(T,family,A,seed):
 shape=(32,2*T)
 if family=='white':v=np.full(shape,255.)
 elif family=='constant':v=np.full(shape,255-A,dtype=float)
 elif family=='horizontal_ramp':v=np.tile(np.linspace(255-2*A,255,2*T),(32,1))
 elif family=='vertical_ramp':v=np.tile(np.linspace(255-2*A,255,32)[:,None],(1,2*T))
 else:v=np.random.default_rng(seed).normal(255-A,A,shape)
 return np.clip(np.rint(v),0,255).astype(np.uint8)

def scalar_features(gray,bands):return scalar_source(gray,np.ones_like(gray,bool),bands)[0]

def fresh(inputs,hidden):
 rng=np.random.default_rng(20261003);a=rng.normal(0,1/math.sqrt(inputs-1),(inputs,hidden));a[-1]=0;b=rng.normal(0,1/math.sqrt(hidden),(hidden+1,30));b[-1]=0;return dict(W1=a,W2=b)
assert sha(r['starting_checkpoint'])==r['starting_checkpoint_sha256'];saved=np.load(r['starting_checkpoint']);arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');architecture={a:a.rsplit('_',1)[1] for a in arms};initial={'W1':None,'W2':None};P={a:{k:saved[a+'_'+k].copy() for k in initial} for a in arms};mom={a:{k:saved[a+'_m_'+k].copy() for k in initial} for a in arms};vel={a:{k:saved[a+'_v_'+k].copy() for k in initial} for a in arms};steps={a:int(saved[a+'_steps']) for a in arms};assert all(v==8960 for v in steps.values());cps=load(O/'checkpoint_manifest.json');checked=0;featureaudits=0;maxdiff=maxsource;started=time.perf_counter()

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
checkpoint(140)
for q in rounds:
 round=q['round'];assert round==rounds.index(q)+141;raw=[k for g in groups for k in streams[g][8*(round-1):8*round]];order=[raw[int(i)] for i in np.random.default_rng(161003+1000000+round).permutation(32)];assert q['source_order']==order;ls={a:{'real':[],'empty':[]} for a in arms};norms={a:[] for a in arms}
 for j,key in enumerate(order):
  n=32*(round-1)+j;row=rows[key];counts[key]+=1;T=len(row['X']['coarse']);kind='white' if n%2==0 else families[((n//2)%12)//3];A=0 if n%2==0 else (8,24,64)[(n//2)%3];seed=None if n%2==0 else 161000+n;recipe=dict(T=T,family=kind,amplitude=A,seed=seed);gray=raster(T,kind,A,seed);assert ledger[n-4480]==dict(occurrence=n,key=key,recipe=recipe,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest());mix={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]}
  if n%97==0:
   for kind,bands in (('coarse',8),('fine',16)):
    d=float(np.max(np.abs(mix[kind]-scalar_features(gray,bands))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1
  for kind in ('real','empty'):
   X=None
   for a,p in P.items():
    X=row['X'][architecture[a]] if kind=='real' else mix[architecture[a]]
    target=(row['target'] if a.startswith('paired') else rows[donors[key]]['target']) if kind=='real' else [];log,h,b=logits(X,p);loss,g=loss_gradient(log,target);normalizer=len(target) if target else len(X);coefficient=4 if kind=='empty' else 1;g=g/normalizer;G={'W1':np.dot(X.T,np.dot(g,p['W2'][:-1].T)*(1-h*h)),'W2':np.dot(b.T,g)};G={k:coefficient*v for k,v in G.items()};norm=math.sqrt(sum(float(np.sum(v*v)) for v in G.values()));ls[a][kind].append(coefficient*(loss/normalizer));norms[a].append(norm)
    if norm>5:G={k:v*(5/norm) for k,v in G.items()}
    steps[a]+=1;t=steps[a]
    for k,v in G.items():mom[a][k]=.9*mom[a][k]+.1*v;vel[a][k]=.999*vel[a][k]+.001*v*v;p[k]-=.01*(mom[a][k]/(1-.9**t))/(np.sqrt(vel[a][k]/(1-.999**t))+1e-8)
 assert q['steps_per_arm']==64*round==steps[arms[0]]
 for a in arms:
  near(q['online_preupdate_objective_mean'][a],{k:float(np.mean(v)) for k,v in ls[a].items()});assert abs(q['max_preclip_gradient_norm'][a]-max(norms[a]))<1e-8
 if round in [z['round'] for z in cps]:checkpoint(round);print(dict(replayed_round=round,seconds=time.perf_counter()-started),flush=True)
assert load(O/'sample_counts.json')==dict(counts)
freeze=load(O/'final_model_freeze.json');assert freeze['original_fresh_initialization_seed']==20261003 and freeze['model_path']==cps[-1]['path'] and freeze['model_sha256']==cps[-1]['sha256'] and freeze['completed_rounds']==last_round and freeze['weight_updates_finished'] and not freeze['CAL_FINAL_author_test_native_exposed']
assert last_round==600 and checked==24 and sum(steps.values())==153600
prior=prior_checks()
dump(O/'resumed_prefix_validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=96,replayed_updates=sum(steps.values())-35840,v1_verified_unique_updates=35840,total_unique_updates=sum(steps.values()),independently_reconstructed_sampling_rounds=nround,checkpoints_verified=checked,training_empty_rasters_verified=len(ledger),scalar_source_features_verified=sourcefeatures,scalar_empty_feature_checks=featureaudits,maximum_scalar_feature_difference=maxdiff,last_checkpoint=freeze['model_path'],last_checkpoint_sha256=freeze['model_sha256'],outputs_verified=0,prior_unique_hash_checks=len(prior),CAL_source_CONTENT_or_pixels_parsed=False,FINAL_unselected_author_test_native_exposed=False))
print(load(O/'resumed_prefix_validation.json'),flush=True)
