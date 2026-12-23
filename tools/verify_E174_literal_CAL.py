"""Verify E174 literal qualification and conditional frozen reading independently."""
from pathlib import Path
from datetime import datetime,timezone
from xml.dom import minidom
from collections import Counter
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,hashlib,subprocess,builtins,time
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import graph_probability,greedy,metric,near,distance
from src.imaging.export_prefix_beam32 import prefix_beam_export32

O=Path('results/E174/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E174_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 131 tests' in q.stderr
alphabet=[None,32]+list(range(1488,1515))+[0xfb4f,39,58];mapping={c:k for k,c in enumerate(alphabet) if c is not None};sources=load('results/E166/v1/acquired_sources.json');summaries=[];reasoncounts=[];retained=[];ready={};spanchecks=0;qualificationchecks=0
for source in sources:
 g=source['source_id'];assert source['role']=='CAL' and load(f'results/E166/v1/{g}/summary.json')['frame_ready'];raw=Path(source['XML']['path']).read_bytes();assert b'<!DOCTYPE' not in raw;nodes=minidom.parseString(raw).getElementsByTagNameNS('*','TextLine');contracts=load(f'results/E166/v1/{g}/line_contract.json');records=load(O/(g+'_qualification.json'));assert len(nodes)==len(contracts)==len(records);counts=Counter();eligible=refs=0;ready[g]=[]
 for node,c,z in zip(nodes,contracts,records):
  strings=node.getElementsByTagNameNS('*','String');values=[s.getAttribute('CONTENT') for s in strings];assert values==[s['content'] for s in c['source_strings']]
  for string,meta in zip(strings,c['source_strings']):
   literal=raw[meta['content_byte_start']:meta['content_byte_end']].decode('utf-8');assert literal==meta['raw_content_utf8'];quote=meta['quote'];decoded=minidom.parseString(('<x CONTENT='+quote+literal+quote+'/>').encode('utf-8')).documentElement.getAttribute('CONTENT');assert decoded==string.getAttribute('CONTENT');spanchecks+=1
  if len(values)!=1:e=dict(eligible=False,reasons=['requires_exactly_one_String'],target=None,codepoints=None)
  else:
   target=values[0];cps=list(map(ord,target));reasons=[]
   if set(target)&set('<>[]()/'):reasons.append('editorial_or_fantasy_marker')
   unknown=sorted(set(cps)-set(alphabet[1:]))
   if unknown:reasons.append('outside_declared_punctuation_export_alphabet')
   if not any(1488<=n<=1514 or n==0xfb4f for n in cps):reasons.append('no_letter_content')
   e=dict(eligible=not reasons,reasons=reasons,target=target,codepoints=cps,unknown_codepoints=[f'U+{n:04X}' for n in unknown])
  x0,y0,x1,y1=c['source_raster_box'];width=max(1,builtins.round((x1-x0)*32/(y1-y0)));T=(width+1)//2;required=len(e['codepoints'])+sum(x==y for x,y in zip(e['codepoints'],e['codepoints'][1:])) if e['eligible'] else None;reasons=list(e['reasons'])
  if not c['geometry_ready']:reasons.append('geometry_not_ready')
  if width>1024:reasons.append('width_cap')
  if required is not None and T<required:reasons.append('infeasible_CTC_target')
  result=dict(eligibility=e,original_source_box=c['source_raster_box'],resized_width=width,T=T,minimum_steps=required,evaluation_ready=not reasons,reasons=reasons,source_labels_changed=False);assert z==dict(source=g,index=c['index'],line_id=node.getAttribute('ID'),original_evaluation_ready=c['evaluation_ready'],qualification=result);qualificationchecks+=1;eligible+=e['eligible'];counts.update(reasons)
  if c['evaluation_ready']:assert not reasons and e['codepoints']==c['target_codepoints'];retained.append(f'{g}:{c["index"]:03d}')
  if not reasons:ready[g].append((c,result));refs+=len(e['codepoints'])
 summaries.append(dict(source=g,lines=len(records),original_ready=sum(c['evaluation_ready'] for c in contracts),literal32_eligible=eligible,ready_rows=len(ready[g]),ready_reference_characters=refs,geometry_frame_inherited_from_E166=True));reasoncounts.append(dict(source=g,reasons=dict(counts)))
assert qualificationchecks==85 and len(retained)==25 and load(O/'source_summaries.json')==summaries and load(O/'reason_counts.json')==reasoncounts and load(O/'retained_original25.json')==retained;gate=all(len(z)>=5 for z in ready.values());N=sum(len(z) for z in ready.values());assert load(O/'qualification_summary.json')==dict(complete=True,qualification_gate_pass=gate,ready_rows=N,ready_rows_per_source={g:len(z) for g,z in ready.items()},minimum_per_source=5,source_labels_changed=False)
freeze=load('results/E172/v1/final_model_freeze.json');assert sha(freeze['model_path'])==r['endpoint_sha256'];assert load(O/'pre_evaluation_model_freeze.json')==dict(model_path=freeze['model_path'],sha256=r['endpoint_sha256'],completed_rounds=600);assert load(O/'post_evaluation_model_check.json')==dict(endpoint_sha256=r['endpoint_sha256'],unchanged=True,model_updates=0);saved=np.load(freeze['model_path']);arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');P={a:{k:saved[a+'_'+k] for k in ('W1','W2')} for a in arms};assert all(int(saved[a+'_steps'])==38400 for a in arms);rows={};white={};manifest=[];scalarcount=0;maxdiff=0.

def scalar(gray,mask,bands):
 a=gray.copy();a[~mask]=255;h,w=a.shape;width=max(1,builtins.round(w*32/h));view=np.asarray(Image.fromarray(a).resize((width,32),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT));ink=1-view.astype(float)/255
 if width%2:ink=np.pad(ink,((0,0),(0,1)))
 T=ink.shape[1]//2;B=np.empty((T,bands))
 for t in range(T):
  for b in range(bands):B[t,b]=ink[b*32//bands:(b+1)*32//bands,2*t:2*t+2].mean()
 X=np.ones((T,5*bands+1));X[:,:-1]=0
 for t in range(T):
  for j,offset in enumerate(range(-2,3)):
   if 0<=t+offset<T:X[t,j*bands:(j+1)*bands]=B[t+offset]
 return X,view

if gate:
 F=np.load(O/'features.npz');assert len(F.files)==2*N
 for source in sources:
  g=source['source_id'];oldfeatures=np.load(f'results/E166/v1/{g}/features.npz')
  with Image.open(source['JPEG']['path']) as image:
   for c,q in ready[g]:
    key=f'{g}:{c["index"]:03d}';fkeys={kind:f'{g}__{c["index"]:03d}__{kind}' for kind in ('coarse','fine')};X={kind:F[fkeys[kind]] for kind in fkeys};gray=np.asarray(image.crop(c['source_raster_box']).convert('L'));mask=np.asarray(Image.open(c['mask_path']))==255
    for kind,bands in (('coarse',8),('fine',16)):
     expected,view=scalar(gray,mask,bands);delta=float(np.max(np.abs(X[kind]-expected)));maxdiff=max(maxdiff,delta);assert delta<=5e-15;scalarcount+=1
    if c['evaluation_ready']:assert np.array_equal(X['coarse'],oldfeatures[c['feature_key']])
    subset='original25' if c['evaluation_ready'] else 'added';rows[key]=dict(role=g,subset=subset,X=X,target=[mapping[k] for k in q['eligibility']['codepoints']]);W={kind:np.zeros_like(matrix) for kind,matrix in X.items()}
    for kind in W:W[kind][:,-1]=1
    white['matched_white:'+key]=dict(role='matched_white:'+g,subset='white',X=W,target=[]);manifest.append(dict(index=key,source=g,source_line_index=c['index'],T=len(X['coarse']),subset=subset,target_codepoints=q['eligibility']['codepoints'],feature_keys=fkeys,source_box=c['source_raster_box'],mask_path=c['mask_path'],source_view_sha256=hashlib.sha256(view.tobytes()).hexdigest()))
else:assert not (O/'features.npz').exists()
assert load(O/'evaluation_manifest.json')==manifest;allrows={**rows,**white};outputs=[json.loads(z) for z in (O/'outputs.jsonl').read_text(encoding='utf-8').splitlines()];expected=[(a,m,k) for a in arms for m in ('greedy','beam32') for k in allrows];assert [(z['arm'],z['mode'],z['index']) for z in outputs]==expected and (len(outputs)==16*N if gate else len(outputs)==0);probs=bounds=0;started=time.perf_counter()
for n,z in enumerate(outputs,1):
 row=allrows[z['index']];X=row['X'][z['arm'].rsplit('_',1)[1]];hidden=np.tanh(X@P[z['arm']]['W1']);log=np.concatenate((hidden,np.ones((len(hidden),1))),axis=1)@P[z['arm']]['W2'];pred=[mapping[k] for k in z['predicted_codepoints']];assert z['subset']==row['subset'] and z['role']==row['role'] and z['target_codepoints']==[alphabet[k] for k in row['target']] and z['target_length']==len(row['target']) and z['decoded_length']==len(pred) and z['edit_errors']==distance(row['target'],pred);assert abs(z['reference_CTC_loss']+graph_probability(log,row['target']))<=1e-8 and abs(z['exact_selected_log_probability']-graph_probability(log,pred))<=1e-8;probs+=2
 if z['mode']=='greedy':assert pred==greedy(log) and z['beam'] is None
 else:
  beam=prefix_beam_export32(log,32);assert beam==z['beam'] and beam['labels']==pred
  for h in beam['hypotheses']:assert h['stored_log_probability']<=graph_probability(log,h['labels'])+1e-8;bounds+=1
 if n%80==0:print(dict(outputs_verified=n,total=len(outputs),seconds=time.perf_counter()-started),flush=True)
M=load(O/'metrics.json');S=load(O/'subset_metrics.json');assert len(M)==32 and len(S)==32
for z in M:near({k:v for k,v in z.items() if k not in ('arm','mode','role')},metric([o for o in outputs if (o['arm'],o['mode'],o['role'])==(z['arm'],z['mode'],z['role'])]))
for z in S:near({k:v for k,v in z.items() if k not in ('arm','mode','role','subset')},metric([o for o in outputs if (o['arm'],o['mode'],o['role'],o['subset'])==(z['arm'],z['mode'],z['role'],z['subset'])]))
def m(a,mode,g):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,mode,g))
full=gate and len(outputs)==16*N;macro=load(O/'macro_metrics.json');assert len(macro)==8
for z in macro:
 expected=float(np.mean([m(z['arm'],z['mode'],g)['CER'] for g in ('cal01','cal02')])) if full else None
 assert z['source_macro_CER']==expected
transport=full and all(m('paired_'+kind,'beam32',g)['CER']<m('mispaired_'+kind,'beam32',g)['CER'] for kind in ('coarse','fine') for g in ('cal01','cal02'));fit=full and all(m('paired_'+kind,'beam32',g)['CER']<=.5 for kind in ('coarse','fine') for g in ('cal01','cal02'));null=full and all(m('paired_'+kind,mode,'matched_white:'+g)['nonempty_outputs']==0 for kind in ('coarse','fine') for mode in ('greedy','beam32') for g in ('cal01','cal02'));s=load(O/'summary.json');assert s==dict(qualification_complete=True,qualification_gate_pass=gate,full_inference_completed=full,rows=85,ready_rows=N,conditional_outputs_expected=16*N,outputs=len(outputs),transport_prediction_pass=transport,source_fit_prediction_pass=fit,matched_white_refusal_prediction_pass=null,primary_engineering_prediction_pass=full and transport and fit and null,accuracy_evaluated=full,model_updates=0,thresholds_selected=0,source_labels_changed=False,CAL_used_for_fitting=False,FINAL_unselected_author_test_native_exposed=False);exposure=load('data/metadata/E174_exposure.json');assert exposure['CAL_previously_exposed_for_qualification'] and exposure['CAL_text_reparsed'] and exposure['CAL_JPEG_loaded_for_inference']==gate and not exposure['CAL_used_for_fitting'] and not exposure['FINAL_unselected_author_test_native_exposed'] and not exposure['source_labels_changed'] and exposure['model_updates']==exposure['thresholds_selected']==0;prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=131,independent_DOM_qualification_rows=qualificationchecks,raw_spans_verified=spanchecks,original25retained=len(retained),scalar_features_verified=scalarcount,maximum_scalar_feature_difference=maxdiff,outputs_verified=len(outputs),metrics_verified=32,subset_metrics_verified=32,graph_probabilities=probs,pruned_bounds=bounds,endpoint_unchanged=True,prior_unique_hash_checks=len(prior),qualification_gate_pass=gate,accuracy_evaluated=full,CAL_used_for_fitting=False,FINAL_unselected_author_test_native_exposed=False));print(load(O/'validation.json'),flush=True)
