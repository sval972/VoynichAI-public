"""E167 independent pixel placement, scalar features and frozen transcript audit."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,hashlib,subprocess,time
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import graph_probability,greedy,distance,metric,near
from src.imaging.ctc_prefix_beam import prefix_beam
O=Path('results/E167/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E167_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert x.returncode==0 and 'Ran 116 tests' in x.stderr
F=np.load(O/'features.npz');manifest=load(O/'intervention_manifest.json');assert len(manifest)==len(F.files)==276;profiles=load(O/'source_support_profiles.json');sources=load('results/E160/v1/acquired_sources.json');rows={};expected_manifest=[];maskcount=0;featurecount=0;maxdiff=0;original_parent=[json.loads(s) for s in Path('results/E165/v1/final_outputs.jsonl').read_text().splitlines()];original_parent={(z['arm'],z['mode'],z['index']):z for z in original_parent if z['role'] in ('fit01','fit02','fit03','fit04')};alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};started=time.perf_counter()
for source in sources:
 source_id=source['source_id'];assert source['role']=='FIT' and source_id in ('fit01','fit02','fit03','fit04');P=Path('results/E160/v1')/source_id;C=load(P/'line_contract.json');old=np.load(P/'features.npz');masks={}
 with Image.open(source['JPEG']['path']) as image:
  counts=np.zeros((image.height,image.width),np.uint16)
  for c in C:
   if not c['geometry_ready']:continue
   with Image.open(c['mask_path']) as m:a=np.array(m)
   assert a.dtype==np.uint8 and set(np.unique(a))<=set((0,255));mask=a==255;masks[c['index']]=mask;x0,y0,x1,y1=c['source_raster_box'];yy,xx=np.nonzero(mask);np.add.at(counts,(yy+y0,xx+x0),1);maskcount+=1
  profile=next(z for z in profiles if z['source']==source_id);assert profile==dict(source=source_id,masks=len(masks),multiple_mask_pixels=int((counts>1).sum()),maximum_coverage=int(counts.max()));assert profile['multiple_mask_pixels']==load(P/'summary.json')['multiple_mask_pixels']
  for c in C:
   if not c['evaluation_ready']:continue
   x0,y0,x1,y1=c['source_raster_box'];gray=np.array(image.crop((x0,y0,x1,y1)).convert('L'));original=masks[c['index']];local=counts[y0:y1,x0:x1];unique=original.copy();unique[local!=1]=False;ambiguous=original.copy();ambiguous[local<=1]=False;assert np.array_equal(unique|ambiguous,original) and not np.any(unique&ambiguous)
   for kind,support in (('full',original),('unique',unique),('ambiguous',ambiguous)):
    key=f'{source_id}__{c["index"]:03d}__{kind}';index=f'{source_id}:{c["index"]:03d}:{kind}';z=next(z for z in manifest if z['index']==index);assert z['feature_key']==key and z['source']==source_id and z['source_line_index']==c['index'] and z['source_box']==c['source_raster_box'] and z['support']==kind and z['source_role']=='FIT' and z['original_E165_index']==f'{source_id}:{c["index"]:03d}' and z['target_codepoints']==c['target_codepoints'];assert z['gray_crop_sha256']==hashlib.sha256(gray.tobytes()).hexdigest() and z['mask_sha256']==sha(z['mask_path']) and z['feature_sha256']==hashlib.sha256(F[key].tobytes()).hexdigest()
    with Image.open(z['mask_path']) as m:stored=np.array(m)
    assert np.array_equal(stored,255*support.astype(np.uint8)) and z['support_pixels']==int(support.sum()) and z['original_support_pixels']==int(original.sum()) and z['empty_support']==(not support.any())
    masked=gray.copy();masked[~support]=255;width=max(1,round((x1-x0)*32/(y1-y0)));view=np.array(Image.fromarray(masked).resize((width,32),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT));ink=1-view.astype(float)/255
    if width%2:ink=np.pad(ink,((0,0),(0,1)))
    T=ink.shape[1]//2;base=np.zeros((T,8))
    for t in range(T):
     for b in range(8):base[t,b]=ink[4*b:4*b+4,2*t:2*t+2].mean()
    X=np.ones((T,41));X[:,:40]=0
    for t in range(T):
     for j,offset in enumerate(range(-2,3)):
      if 0<=t+offset<T:X[t,8*j:8*j+8]=base[t+offset]
    d=float(np.max(np.abs(X-F[key])));assert d<=5e-15 and z['T']==len(X);maxdiff=max(maxdiff,d);featurecount+=1
    if kind=='full':assert np.array_equal(F[key],old[c['feature_key']])
    rows[index]=dict(X=F[key],target=[mapping[k] for k in c['target_codepoints']],role=source_id+':'+kind,source=source_id,support=kind,parent=z['original_E165_index']);expected_manifest.append(index)
assert [z['index'] for z in manifest]==expected_manifest and maskcount==194 and featurecount==276
assert sha(r['model_path'])==r['model_sha256'];archive=np.load(r['model_path']);arms=r['arms'];expected=[(a,m,k) for a in arms for m in ('greedy','beam32') for k in rows];outputs=[json.loads(s) for s in (O/'outputs.jsonl').read_text().splitlines()];assert [(z['arm'],z['mode'],z['index']) for z in outputs]==expected[:len(outputs)];probs=0;bounds=0;parentmatches=0
for n,z in enumerate(outputs,1):
 row=rows[z['index']];h=np.tanh(np.dot(row['X'],archive[z['arm']+'_W1']));a=np.dot(np.concatenate([h,np.ones((len(h),1))],axis=1),archive[z['arm']+'_W2']);pred=[mapping[c] for c in z['predicted_codepoints']];assert z['role']==row['role'] and z['target_codepoints']==[alphabet[k] for k in row['target']] and z['target_length']==len(row['target']) and z['decoded_length']==len(pred) and z['edit_errors']==distance(row['target'],pred);assert abs(z['reference_CTC_loss']+graph_probability(a,row['target']))<1e-8 and abs(z['exact_selected_log_probability']-graph_probability(a,pred))<1e-8;probs+=2
 if z['mode']=='greedy':assert pred==greedy(a) and z['beam'] is None
 else:
  beam=prefix_beam(a,32);assert pred==beam['labels']==z['beam']['labels'] and abs(beam['stored_log_probability']-z['beam']['stored_log_probability'])<1e-8
  for item in z['beam']['hypotheses']:assert item['stored_log_probability']<=graph_probability(a,item['labels'])+1e-8;bounds+=1
 if row['support']=='full':
  prev=original_parent[(z['arm'],z['mode'],row['parent'])]
  for k in ('target_codepoints','predicted_codepoints','target_length','decoded_length','edit_errors'):assert z[k]==prev[k]
  assert abs(z['exact_selected_log_probability']-prev['exact_selected_log_probability'])<1e-8 and abs(z['reference_CTC_loss']-prev['reference_CTC_loss'])<1e-8;parentmatches+=1
 if n%276==0:print(dict(verified_outputs=n,total=len(outputs),seconds=time.perf_counter()-started),flush=True)
metrics=load(O/'metrics.json');assert len(metrics)==96
for q in metrics:near({k:v for k,v in q.items() if k not in ('arm','mode','role')},metric([z for z in outputs if (z['arm'],z['mode'],z['role'])==(q['arm'],q['mode'],q['role'])]))
full=len(outputs)==2208;macros=load(O/'macro_metrics.json');assert len(macros)==24
for q in macros:
 val=float(np.mean([next(z['CER'] for z in metrics if (z['arm'],z['mode'],z['role'])==(q['arm'],q['mode'],g+':'+q['support'])) for g in ('fit01','fit02','fit03','fit04')])) if full else None
 if val is None:assert q['source_macro_CER'] is None
 else:assert abs(q['source_macro_CER']-val)<1e-12
def macro(a,k):return next(z['source_macro_CER'] for z in macros if (z['arm'],z['mode'],z['support'])==(a,'beam32',k))
def m(a,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,'beam32',g))
primary=full and macro('paired_4','unique')<=macro('paired_4','full')+.10 and all(m('paired_4',g+':unique')['CER']<m('mispaired_4',g+':unique')['CER'] for g in ('fit01','fit02','fit03','fit04'));secondary=full and macro('paired_4','ambiguous')>=macro('paired_4','unique');s=load(O/'summary.json');assert s['full_completed']==full and s['outputs']==len(outputs) and s['planned_outputs']==2208 and s['ready_rows']==92 and s['interventions']==276 and s['primary_pass']==primary and s['secondary_pass']==secondary and s['model_updates']==0 and not s['source_glyph_truth_certified'] and not s['source_labels_changed'] and not s['CAL_source_CONTENT_or_pixels_accessed'] and not s['FINAL_unselected_author_test_native_exposed'];ex=load('data/metadata/E167_exposure.json');assert not ex['new_source_members'] and ex['model_updates']==0 and not ex['source_labels_changed'] and not ex['CAL_source_CONTENT_or_pixels_accessed'] and not ex['FINAL_unselected_author_test_native_exposed'];prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=116,independent_coverage_masks=maskcount,independently_verified_features=featurecount,maximum_scalar_feature_difference=maxdiff,outputs_verified=len(outputs),original_E165_outputs_matched=parentmatches,metrics_verified=96,macro_rows_verified=24,independent_graph_probabilities=probs,pruned_prefix_bounds=bounds,prior_unique_hash_checks=len(prior),CAL_source_CONTENT_or_pixels_parsed_for_design_or_inference=False,model_updates=0));print(load(O/'validation.json'))
