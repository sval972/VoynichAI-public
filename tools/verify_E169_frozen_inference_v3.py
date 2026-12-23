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
O=Path('results/E169/v3');assert not (O/'validation.json').exists();r=load('data/metadata/E169_preregistration_v3.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 96 tests' in x.stderr
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};rows={};groups={};manifest=load('results/E169/v2/training_manifest.json');mm=[];feature_archive=np.load('results/E169/v2/features.npz');sourcefeatures=0;maxsource=0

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
assert manifest==mm and len(rows)==92 and sourcefeatures==184 and len(feature_archive.files)==184;donors={k:v[(i+1)%len(v)] for g,v in groups.items() for i,k in enumerate(v)};pre=load('results/E169/v2/preflight.json');assert pre['cyclic_donors']==donors and pre['groups']==groups and pre['all_groups_retained_despite_E160_gate_failure'] and pre['parameter_counts']=={'coarse':4574,'fine':4581} and not pre['source_labels_changed'];ex=load('data/metadata/E169_exposure.json');assert ex['all92readyrows_retained'] and ex['E160_original_data_gate_remains_failed'] and not ex['CAL_source_CONTENT_or_pixels_parsed'] and not ex['FINAL_unselected_author_test_native_exposed'] and not ex['new_source_members'] and not ex['source_labels_changed']
pv=load('results/E169/v2/resumed_prefix_validation.json');assert pv['status']=='pass' and pv['replayed_updates']==117760 and pv['total_unique_updates']==153600
assert sha('tools/verify_E169_resumed_training_prefix_v3.py')==pv['verifier_sha256']
last_round=600;nround=460;checked=24;featureaudits=pv['scalar_empty_feature_checks'];maxdiff=maxsource;started=time.perf_counter()
arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');architecture={a:a.rsplit('_',1)[1] for a in arms};freeze=load(O/'final_model_freeze.json');assert freeze['completed_rounds']==600 and freeze['new_weight_updates']==0 and sha(freeze['model_path'])==r['endpoint_sha256']==freeze['model_sha256']==pv['last_checkpoint_sha256']
saved=np.load(freeze['model_path']);P={a:{k:saved[a+'_'+k].copy() for k in ('W1','W2')} for a in arms};steps={a:int(saved[a+'_steps']) for a in arms};assert all(t==38400 for t in steps.values());counts=Counter(load('results/E169/v2/sample_counts.json'))
ledger=[json.loads(z) for z in Path('results/E169/v2/empty_training_ledger.jsonl').read_text().splitlines()]
families=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise')
def logits(X,p):
 h=np.tanh(np.dot(X,p['W1']));b=np.concatenate((h,np.ones((len(h),1))),axis=1);return np.dot(b,p['W2']),h,b
def raster(T,family,A,seed):
 shape=(32,2*T)
 if family=='white':v=np.full(shape,255.)
 elif family=='constant':v=np.full(shape,255-A,dtype=float)
 elif family=='horizontal_ramp':v=np.tile(np.linspace(255-2*A,255,2*T),(32,1))
 elif family=='vertical_ramp':v=np.tile(np.linspace(255-2*A,255,32)[:,None],(1,2*T))
 else:v=np.random.default_rng(seed).normal(255-A,A,shape)
 return np.clip(np.rint(v),0,255).astype(np.uint8)
def scalar_features(gray,bands):return scalar_source(gray,np.ones_like(gray,bool),bands)[0]
nulls={}
for T in (40,80,160,320):
 for family in families:
  for A in (0,8,24,64):
   seed=156000+10000*T+100*families.index(family)+A;gray=raster(T,family,A,seed);X={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]};nulls[f'background:{T}:{family}:{A}']=dict(X=X,target=[],role='reused_letter_free_background')
prospective=load(O/'prospective_background_manifest.json');assert len(prospective)==16;freshhashes=set();allhashes={hashlib.sha256(raster(T,family,A,156000+10000*T+100*families.index(family)+A).tobytes()).hexdigest() for T in (40,80,160,320) for family in families for A in (0,8,24,64)}
for i,(T,A) in enumerate((T,A) for T in (40,80,160,320) for A in (0,8,24,64)):
 seed=169000+10000*T+A;gray=raster(T,'Gaussian_noise',A,seed);X={'coarse':features(gray,np.ones_like(gray,dtype=bool))[0],'fine':finer_features(gray,np.ones_like(gray,dtype=bool))[0]};rh=hashlib.sha256(gray.tobytes()).hexdigest();freshhashes.add(rh);assert prospective[i]==dict(T=T,amplitude=A,seed=seed,raster_sha256=rh,features_sha256={kind:hashlib.sha256(X[kind].tobytes()).hexdigest() for kind in ('coarse','fine')});nulls[f'prospective_Gaussian:{T}:{A}']=dict(X=X,target=[],role='prospective_Gaussian_background')
for row in nulls.values():
 for kind,bands in (('coarse',8),('fine',16)):
  # Independently regenerate the construction from its exact index.
  parts=next(k.split(':') for k,z in nulls.items() if z is row);T=int(parts[1]);A=int(parts[-1]);family=parts[2] if parts[0]=='background' else 'Gaussian_noise';seed=156000+10000*T+100*families.index(family)+A if parts[0]=='background' else 169000+10000*T+A;gray=raster(T,family,A,seed);d=float(np.max(np.abs(row['X'][kind]-scalar_features(gray,bands))));assert d<=5e-15;maxdiff=max(maxdiff,d);featureaudits+=1
assert len(freshhashes-allhashes)==12
allrows={**rows,**nulls};outputs=[json.loads(z) for z in (O/'final_outputs.jsonl').read_text().splitlines()];assert len(outputs)==1376;old=[json.loads(z) for z in Path('results/E169/v2/final_outputs.jsonl').read_text().splitlines()];assert len(old)==319;assert all({k:v for k,v in z.items() if k!='seconds'}=={k:v for k,v in outputs[i].items() if k!='seconds'} for i,z in enumerate(old));expected=[(a,m,k) for a in arms for m in ('greedy','beam32') for k in allrows];assert [(z['arm'],z['mode'],z['index']) for z in outputs]==expected[:len(outputs)];probs=0;bounds=0
for n,z in enumerate(outputs,1):
 row=allrows[z['index']];log=logits(row['X'][architecture[z['arm']]],P[z['arm']])[0];pred=[mapping[c] for c in z['predicted_codepoints']];assert z['role']==row['role'] and z['target_codepoints']==[alphabet[k] for k in row['target']] and z['target_length']==len(row['target']) and z['decoded_length']==len(pred) and z['edit_errors']==distance(row['target'],pred);assert abs(z['reference_CTC_loss']+graph_probability(log,row['target']))<1e-8 and abs(z['exact_selected_log_probability']-graph_probability(log,pred))<1e-8;probs+=2
 if z['mode']=='greedy':assert pred==greedy(log) and z['beam'] is None
 else:
  beam=prefix_beam(log,32);assert pred==beam['labels']==z['beam']['labels'] and abs(beam['stored_log_probability']-z['beam']['stored_log_probability'])<1e-8
  for h in z['beam']['hypotheses']:assert h['stored_log_probability']<=graph_probability(log,h['labels'])+1e-8;bounds+=1
 if n%172==0:print(dict(verified_outputs=n,total=len(outputs),seconds=time.perf_counter()-started),flush=True)
metrics=load(O/'metrics.json');assert len(metrics)==48
for m in metrics:near({k:v for k,v in m.items() if k not in ('arm','mode','role')},metric([z for z in outputs if (z['arm'],z['mode'],z['role'])==(m['arm'],m['mode'],m['role'])]))
def m(a,mode,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,mode,g))
full=last_round==600 and len(outputs)==1376;fit=full and all(m('paired_fine','beam32',g)['CER']<=.5 for g in groups);background_roles=('reused_letter_free_background','prospective_Gaussian_background');null=full and all(m('paired_fine',mode,g)['nonempty_outputs']==0 for mode in ('greedy','beam32') for g in background_roles);macro=load(O/'macro_metrics.json');assert len(macro)==8
for q in macro:
 val=float(np.mean([m(q['arm'],q['mode'],g)['CER'] for g in groups])) if full else None
 if val is None:assert q['source_macro_CER'] is None
 else:assert abs(q['source_macro_CER']-val)<1e-12
source_macro={a:next(z['source_macro_CER'] for z in macro if z['arm']==a and z['mode']=='beam32') for a in arms};practice=full and source_macro['paired_fine']<=source_macro['paired_coarse']-.02 and all(m('paired_fine','beam32',g)['CER']<m('mispaired_fine','beam32',g)['CER'] for g in groups);totals=load(O/'background_totals.json');assert len(totals)==8
for q in totals:assert q['nonempty_outputs']==sum(m(q['arm'],q['mode'],g)['nonempty_outputs'] for g in background_roles) and q['decoded_codepoints']==sum(m(q['arm'],q['mode'],g)['decoded_codepoints'] for g in background_roles)
s=load(O/'summary.json');assert s['full_budget_completed']==full and s['completed_rounds']==last_round and s['updates_per_arm']==64*last_round and s['total_updates']==sum(steps.values()) and s['new_unique_updates']==sum(steps.values())-35840 and s['outputs']==len(outputs) and s['primary_practice_prediction_pass']==practice and s['source_fit_prediction_pass']==fit and s['background_refusal_prediction_pass']==null and s['primary_engineering_prediction_pass']==(practice and fit and null);assert s['balanced_sample_counts']=={g:sum(counts[k] for k in keys) for g,keys in groups.items()} and not s['CAL_source_CONTENT_or_pixels_parsed'] and not s['FINAL_unselected_author_test_native_exposed'] and not s['source_glyph_truth_certified'] and not s['source_labels_changed'] and s['training_only'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),training_prefix_validation_sha256=sha('results/E169/v2/resumed_prefix_validation.json'),preserved_partial_outputs_compared=319,new_weight_updates_this_execution=0,fixture_tests=96,replayed_updates=sum(steps.values())-35840,v1_verified_unique_updates=35840,total_unique_updates=sum(steps.values()),independently_reconstructed_sampling_rounds=nround,checkpoints_verified=checked,training_empty_rasters_verified=len(ledger),scalar_source_features_verified=sourcefeatures,scalar_empty_feature_checks=featureaudits,maximum_scalar_feature_difference=maxdiff,prospective_new_nonwhite_rasters=len(freshhashes-allhashes),outputs_verified=len(outputs),metrics_verified=48,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,prior_unique_hash_checks=len(prior),CAL_source_CONTENT_or_pixels_parsed=False,FINAL_unselected_author_test_native_exposed=False));print(load(O/'validation.json'))
