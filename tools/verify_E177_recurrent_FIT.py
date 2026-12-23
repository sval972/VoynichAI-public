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
from src.imaging.recurrent_replay_audit import replay_objective
from src.imaging.recurrent_numerical_audit import scalar_forward
from src.imaging.export_prefix_beam32 import prefix_beam_export32 as prefix_beam
from xml.dom import minidom
from src.imaging.line_ctc_control import features
from src.imaging.finer_bands import finer_features
from PIL import Image
O=Path('results/E177/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E177_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 157 tests' in x.stderr
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f,39,58];mapping={c:k for k,c in enumerate(alphabet) if c is not None};rows={};groups={};manifest=load(O/'training_manifest.json');mm=[];feature_archive=np.load(O/'features.npz');sourcefeatures=0;maxsource=0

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
 group=source['source_id'];assert source['role']=='FIT';folder=Path('results/E160/v1')/group;old=np.load(folder/'features.npz');groups[group]=[];qualified={z['index']:z for z in load('results/E170/v1/'+group+'_qualification.json')};nodes=minidom.parseString(Path(source['XML']['path']).read_bytes()).getElementsByTagNameNS('*','TextLine')
 with Image.open(source['JPEG']['path']) as image:
  for c in load(folder/'line_contract.json'):
   q=qualified[c['index']]['qualification'];strings=nodes[c['index']].getElementsByTagNameNS('*','String');literal=[z.getAttribute('CONTENT') for z in strings];assert literal==[z['content'] for z in c['source_strings']]
   target=list(map(ord,literal[0])) if len(literal)==1 else None;box=c['source_raster_box'];width=max(1,builtins.round((box[2]-box[0])*32/(box[3]-box[1])));T=(width+1)//2
   literal_ok=len(literal)==1 and not set(literal[0])&set('<>[]()/') and not set(target)-set(alphabet[1:]) and any(1488<=n<=1514 or n==0xfb4f for n in target)
   minimum=len(target)+sum(x==y for x,y in zip(target,target[1:])) if literal_ok else None;ready=bool(literal_ok and c['geometry_ready'] and width<=1024 and T>=minimum)
   assert q['evaluation_ready']==ready
   if not ready:continue
   assert target==q['eligibility']['codepoints'];codepoints=target
   if c['evaluation_ready']:assert codepoints==c['target_codepoints']
   key=f'{group}:{c["index"]:03d}';gray=np.array(image.crop(c['source_raster_box']).convert('L'));mask=np.array(Image.open(c['mask_path']))==255;fkeys={kind:group+'__'+f'{c["index"]:03d}'+'__'+kind for kind in ('coarse','fine')};X={kind:feature_archive[fkeys[kind]] for kind in fkeys}
   for kind,bands in (('coarse',8),('fine',16)):
    expected,view=scalar_source(gray,mask,bands);d=float(np.max(np.abs(X[kind]-expected)));assert d<=5e-15;maxsource=max(maxsource,d);sourcefeatures+=1
   if c['evaluation_ready']:assert np.array_equal(X['coarse'],old[c['feature_key']])
   recovered=np.ones_like(X['coarse'])
   for t in range(len(recovered)):
    for j in range(5):
     for band in range(8):recovered[t,8*j+band]=(X['fine'][t,16*j+2*band]+X['fine'][t,16*j+2*band+1])/2
   assert np.max(np.abs(recovered-X['coarse']))<=5e-15;rows[key]=dict(X=X,target=[mapping[k] for k in codepoints],role=group,subset='original92' if c['evaluation_ready'] else 'added');groups[group].append(key);mm.append(dict(key=key,source=group,index=c['index'],feature_keys=fkeys,target_codepoints=codepoints,subset=rows[key]['subset'],T=len(X['coarse']),role='FIT',source_box=c['source_raster_box'],source_view_sha256=hashlib.sha256(view.tobytes()).hexdigest()))
N=len(rows);assert manifest==mm and N==load('results/E170/v1/summary.json')['new_contract_ready_rows'] and sum(z['subset']=='original92' for z in rows.values())==92 and sourcefeatures==2*N and len(feature_archive.files)==2*N;donors={};offsets={}
for group,keys in groups.items():
 for i,key in enumerate(keys):
  for j in range(1,len(keys)):
   candidate=keys[(i+j)%len(keys)];target=rows[candidate]['target'];needed=len(target)+sum(x==y for x,y in zip(target,target[1:]))
   if target!=rows[key]['target'] and needed<=len(rows[key]['X']['coarse']):donors[key]=candidate;offsets[key]=j;break
  else:raise AssertionError('No distinct feasible donor')
pre=load(O/'preflight.json');assert pre['cyclic_donors']==donors and pre['donor_offsets']==offsets and pre['groups']==groups and pre['original92retained'] and pre['rows']==N and pre['parameter_counts']=={'coarse':4688,'fine':4748} and not pre['source_labels_changed'];ex=load('data/metadata/E177_exposure.json');assert ex['all_original92_retained'] and not ex['CAL_source_CONTENT_or_pixels_parsed'] and not ex['FINAL_unselected_author_test_native_exposed'] and not ex['new_source_members'] and not ex['source_labels_changed']
rounds=load(O/'training_rounds.json');nround=len(rounds);last_round=nround;assert 1<=nround<=600;streams={}
for g,(source,keys) in enumerate(groups.items()):
 values=[]
 for cycle in range(math.ceil(8*last_round/len(keys))):values.extend(keys[int(i)] for i in np.random.default_rng(172003+10000*g+cycle).permutation(len(keys)))
 streams[source]=values[:8*last_round]
ledger=[json.loads(z) for z in (O/'empty_training_ledger.jsonl').read_text().splitlines()];assert len(ledger)==32*nround;counts=Counter({k:0 for k in rows});families=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise')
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
 rng=np.random.default_rng(177003);P={}
 for direction in ('f','b'):
  P['W'+direction]=rng.normal(0,1/math.sqrt(inputs-1),(inputs,hidden));P['W'+direction][-1]=0;P['U'+direction]=rng.normal(0,.1/math.sqrt(hidden),(hidden,hidden))
 P['Wo']=rng.normal(0,1/math.sqrt(2*hidden),(2*hidden+1,32));P['Wo'][-1]=0;return P
base={'coarse':fresh(41,24),'fine':fresh(81,18)};arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');architecture={a:a.rsplit('_',1)[1] for a in arms};initial={k:None for k in ('Wf','Uf','Wb','Ub','Wo')};P={a:{k:v.copy() for k,v in base[architecture[a]].items()} for a in arms};mom={a:{k:np.zeros_like(v) for k,v in P[a].items()} for a in arms};vel={a:{k:np.zeros_like(v) for k,v in P[a].items()} for a in arms};steps={a:0 for a in arms};cps=load(O/'checkpoint_manifest.json');checked=0;featureaudits=0;maxdiff=maxsource;started=time.perf_counter()

def logits(X,p):return replay_objective(X,p,[])[2],None,None

def checkpoint(k):
 global checked
 rec=next(z for z in cps if z['round']==k);assert sha(rec['path'])==rec['sha256'];F=np.load(rec['path'])
 for a in arms:
  assert int(F[a+'_steps'])==steps[a]==rec['steps_per_arm']
  for name in initial:
   for prefix,source in [('',P),('_m',mom),('_v',vel)]:assert np.array_equal(F[a+prefix+'_'+name],source[a][name]),(k,a,name,prefix)
 checked+=1
checkpoint(0)
for q in rounds:
 round=q['round'];assert round==rounds.index(q)+1;raw=[k for g in groups for k in streams[g][8*(round-1):8*round]];order=[raw[int(i)] for i in np.random.default_rng(172003+1000000+round).permutation(32)];assert q['source_order']==order;ls={a:{'real':[],'empty':[]} for a in arms};norms={a:[] for a in arms}
 for j,key in enumerate(order):
  n=32*(round-1)+j;row=rows[key];counts[key]+=1;T=len(row['X']['coarse']);kind='white' if n%2==0 else families[((n//2)%12)//3];A=0 if n%2==0 else (8,24,64)[(n//2)%3];seed=None if n%2==0 else 161000+n;recipe=dict(T=T,family=kind,amplitude=A,seed=seed);gray=raster(T,kind,A,seed);assert ledger[n]==dict(occurrence=n,key=key,recipe=recipe,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest());mix={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]}
  if n%97==0:
   for kind,bands in (('coarse',8),('fine',16)):
    d=float(np.max(np.abs(mix[kind]-scalar_features(gray,bands))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1
  for kind in ('real','empty'):
   X=None
   for a,p in P.items():
    X=row['X'][architecture[a]] if kind=='real' else mix[architecture[a]]
    target=(row['target'] if a.startswith('paired') else rows[donors[key]]['target']) if kind=='real' else [];value,G,_=replay_objective(X,p,target);norm=math.sqrt(sum(float(np.sum(v*v)) for v in G.values()));ls[a][kind].append(value);norms[a].append(norm)
    if norm>5:G={k:v*(5/norm) for k,v in G.items()}
    steps[a]+=1;t=steps[a]
    for k,v in G.items():mom[a][k]=.9*mom[a][k]+.1*v;vel[a][k]=.999*vel[a][k]+.001*v*v;p[k]-=.01*(mom[a][k]/(1-.9**t))/(np.sqrt(vel[a][k]/(1-.999**t))+1e-8)
 assert q['steps_per_arm']==64*round==steps[arms[0]]
 for a in arms:
  near(q['online_preupdate_objective_mean'][a],{k:float(np.mean(v)) for k,v in ls[a].items()});assert abs(q['max_preclip_gradient_norm'][a]-max(norms[a]))<1e-8
 if round in [z['round'] for z in cps]:checkpoint(round);print(dict(replayed_round=round,seconds=time.perf_counter()-started),flush=True)
assert load(O/'sample_counts.json')==dict(counts)
freeze=load(O/'final_model_freeze.json');assert freeze['fresh_initialization_seed']==177003 and freeze['model_path']==cps[-1]['path'] and freeze['model_sha256']==cps[-1]['sha256'] and freeze['completed_rounds']==last_round and freeze['weight_updates_finished'] and not freeze['CAL_FINAL_author_test_native_exposed'];nulls={}
for T in (40,80,160,320):
 for family in families:
  for A in (0,8,24,64):
   seed=156000+10000*T+100*families.index(family)+A;gray=raster(T,family,A,seed);X={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]};nulls[f'background:{T}:{family}:{A}']=dict(X=X,target=[],role='reused_letter_free_background',subset='background')
prospective=load(O/'prospective_background_manifest.json');reused=load(O/'reused_E172_background_manifest.json');assert len(prospective)==len(reused)==16 and reused==load('results/E172/v1/prospective_background_manifest.json');freshhashes=set();allhashes={hashlib.sha256(raster(T,family,A,156000+10000*T+100*families.index(family)+A).tobytes()).hexdigest() for T in (40,80,160,320) for family in families for A in (0,8,24,64)}
for seedbase,prefix,role,records in ((172000,'reused_E172_Gaussian','reused_E172_Gaussian_background',reused),(177000,'prospective_E177_Gaussian','prospective_Gaussian_background',prospective)):
 for i,(T,A) in enumerate((T,A) for T in (40,80,160,320) for A in (0,8,24,64)):
  seed=seedbase+10000*T+A;gray=raster(T,'Gaussian_noise',A,seed);X={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]};rh=hashlib.sha256(gray.tobytes()).hexdigest();assert records[i]==dict(T=T,amplitude=A,seed=seed,raster_sha256=rh,features_sha256={kind:hashlib.sha256(X[kind].tobytes()).hexdigest() for kind in ('coarse','fine')});nulls[f'{prefix}:{T}:{A}']=dict(X=X,target=[],role=role,subset='background')
  if seedbase==172000:allhashes.add(rh)
  else:freshhashes.add(rh)
  for kind,bands in (('coarse',8),('fine',16)):
   d=float(np.max(np.abs(X[kind]-scalar_features(gray,bands))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1
for key,row in nulls.items():
 if not key.startswith('background:'):continue
 parts=key.split(':');T=int(parts[1]);family=parts[2];A=int(parts[-1]);gray=raster(T,family,A,156000+10000*T+100*families.index(family)+A)
 for kind,bands in (('coarse',8),('fine',16)):
  d=float(np.max(np.abs(row['X'][kind]-scalar_features(gray,bands))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1
assert len(freshhashes-allhashes)==12
allrows={**rows,**nulls};outputs=[json.loads(z) for z in (O/'final_outputs.jsonl').read_text().splitlines()];expected=[(a,m,k) for a in arms for m in ('greedy','beam32') for k in allrows];assert [(z['arm'],z['mode'],z['index']) for z in outputs]==expected[:len(outputs)];probs=0;bounds=0;scalar_logits=0;maxlogits=0.;logcache={}
for a in arms:
 for key,row in allrows.items():
  X=row['X'][architecture[a]];log=logits(X,P[a])[0];independent=scalar_forward(X,P[a])[0];d=float(np.max(np.abs(log-independent)));assert d<=1e-10;maxlogits=max(maxlogits,d);scalar_logits+=1;logcache[a,key]=log
 print(dict(scalar_emissions_verified=scalar_logits,seconds=time.perf_counter()-started),flush=True)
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
s=load(O/'summary.json');assert s['historical_comparator_prediction_pass']==historicalpass and s['recurrent_parameter_counts']=={'coarse':4688,'fine':4748} and s['architecture_dated_before_CAL'];assert s['original_ready_rows']==92 and s['new_ready_rows']==N-92 and s['total_ready_rows']==N and s['literal_alphabet_classes']==32;assert s['full_budget_completed']==full and s['completed_rounds']==last_round and s['updates_per_arm']==64*last_round and s['total_updates']==sum(steps.values()) and s['outputs']==len(outputs) and s['primary_practice_prediction_pass']==practice and s['source_fit_prediction_pass']==fit and s['background_refusal_prediction_pass']==null and s['primary_engineering_prediction_pass']==(practice and fit and null);assert s['balanced_sample_counts']=={g:sum(counts[k] for k in keys) for g,keys in groups.items()} and not s['CAL_source_CONTENT_or_pixels_parsed'] and not s['FINAL_unselected_author_test_native_exposed'] and not s['source_glyph_truth_certified'] and not s['source_labels_changed'] and s['training_only'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',scalar_emission_matrices_verified=scalar_logits,maximum_scalar_emission_difference=maxlogits,created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=157,replayed_updates=sum(steps.values()),independently_reconstructed_sampling_rounds=nround,checkpoints_verified=checked,training_empty_rasters_verified=len(ledger),scalar_source_features_verified=sourcefeatures,scalar_empty_feature_checks=featureaudits,maximum_scalar_feature_difference=maxdiff,prospective_new_nonwhite_rasters=len(freshhashes-allhashes),outputs_verified=len(outputs),metrics_verified=56,subset_metrics_verified=64,independent_literal_qualification_rows=194,original_ready_rows=92,total_ready_rows=N,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,prior_unique_hash_checks=len(prior),CAL_source_CONTENT_or_pixels_parsed=False,FINAL_unselected_author_test_native_exposed=False));print(load(O/'validation.json'))
