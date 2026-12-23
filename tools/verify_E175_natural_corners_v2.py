"""Independent pixel, scalar-feature and sequence-probability audit of E175."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,hashlib,subprocess,time,builtins
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import graph_probability,greedy,distance
from src.imaging.export_prefix_beam32 import prefix_beam_export32

def equal_recomputed(a,b):
 if isinstance(a,float):assert abs(a-b)<=1e-8,(a,b)
 elif isinstance(a,dict):
  assert set(a)==set(b)
  for k in a:equal_recomputed(a[k],b[k])
 elif isinstance(a,list):
  assert len(a)==len(b)
  for x,y in zip(a,b):equal_recomputed(x,y)
 else:assert a==b,(a,b)

O=Path('results/E175/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E175_preregistration.json');amendment=load('data/metadata/E175_verifier_rounding_amendment_v2.json');assert amendment['new_verifier_sha256']==sha(__file__);assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 141 tests' in q.stderr
C=load(O/'crop_manifest.json');Q=load(O/'positive_control_manifest.json');A=load(O/'annotations.json');assert len(C)==len(A)==16 and len(Q)==4;freeze=load(O/'annotation_freeze.json');assert freeze['annotations_sha256']==sha(O/'annotations.json') and freeze['crop_manifest_sha256']==sha(O/'crop_manifest.json') and not freeze['candidate_outputs_or_logits_computed'];commit=load('logs/E175_annotation_freeze_commit.json');assert commit['annotations_sha256']==freeze['annotations_sha256'];base=['git','-c','safe.directory='+Path.cwd().as_posix()];raw=subprocess.run(base+['show',commit['head']+':results/E175/v1/annotations.json'],capture_output=True,check=True).stdout;assert hashlib.sha256(raw).hexdigest()==freeze['annotations_sha256'];assert subprocess.run(base+['cat-file','-e',commit['head']+':results/E175/v1/outputs.jsonl'],capture_output=True).returncode!=0
sources=load('results/E160/v1/acquired_sources.json');training=load('results/E172/v1/training_manifest.json');original=np.load('results/E172/v1/features.npz');F=np.load(O/'features.npz');assert len(F.files)==40;manifest=load(O/'evaluation_manifest.json');assert len(manifest)==20;alphabet=[None,32]+list(range(1488,1515))+[0xfb4f,39,58];mapping={c:k for k,c in enumerate(alphabet) if c is not None};annotation={};rows={};pixelchecks=scalarchecks=0;maximum=0.;start=time.perf_counter()

def scalar(gray,mask,bands):
 a=gray.copy();a[~mask]=255;h,w=a.shape;width=max(1,builtins.round(w*32/h));view=np.asarray(Image.fromarray(a).resize((width,32),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT));ink=1-view.astype(float)/255
 if width%2:ink=np.pad(ink,((0,0),(0,1)))
 T=ink.shape[1]//2;X=np.zeros((T,5*bands+1));X[:,-1]=1;B=np.empty((T,bands))
 for t in range(T):
  for b in range(bands):B[t,b]=ink[b*32//bands:(b+1)*32//bands,2*t:2*t+2].mean()
 for t in range(T):
  for j,offset in enumerate(range(-2,3)):
   if 0<=t+offset<T:X[t,j*bands:(j+1)*bands]=B[t+offset]
 return X,view

for source_index,source in enumerate(sources):
 g=source['source_id'];assert source['role']=='FIT'
 with Image.open(source['JPEG']['path']) as im:
  rgb=np.asarray(im.convert('RGB'));h,w=rgb.shape[:2];assert min(w,h)>=192;boxes=[[0,0,192,192],[w-192,0,w,192],[0,h-192,192,h],[w-192,h-192,w,h]];names=('top_left','top_right','bottom_left','bottom_right')
  for j,(box,name) in enumerate(zip(boxes,names)):
   c=C[source_index*4+j];a=A[source_index*4+j];assert c['key']==a['key']=='corner:'+g+':'+name and c['source']==g and c['box']==box and c['source_dimensions']==[w,h] and c['source_path']==source['JPEG']['path'] and c['source_sha256']==sha(c['source_path']) and c['crop_sha256']==a['crop_sha256']==sha(c['crop_path']);x0,y0,x1,y1=box;pixels=rgb[y0:y1,x0:x1];np.testing.assert_array_equal(np.asarray(Image.open(c['crop_path'])),pixels);assert hashlib.sha256(pixels.tobytes()).hexdigest()==c['RGB_pixel_sha256'];pixelchecks+=1
   z=a['annotation'];fields=('visible_writing_or_marks','edge_binding_or_outside_paper','faint_or_undecidable','apparently_writing_free_paper');assert set(z)==set(fields)|{'rationale','independent_adjudication'} and all(type(z[k]) is bool for k in fields) and any(z[k] for k in fields) and z['independent_adjudication'] is False and 1<=len(z['rationale'])<=600;assert not z['apparently_writing_free_paper'] or not any(z[k] for k in fields[:3]);annotation[c['key']]=z
  q=Q[source_index];first=next(z for z in training if z['source']==g);contract=load(f'results/E160/v1/{g}/line_contract.json')[first['index']];assert q['key']==first['key'] and q['box']==contract['source_raster_box'] and q['mask_path']==contract['mask_path'] and q['mask_sha256']==sha(q['mask_path']) and q['target_codepoints']==first['target_codepoints'] and q['subset']==first['subset'] and q['original_feature_keys']==first['feature_keys'] and q['source_path']==source['JPEG']['path'] and q['source_sha256']==sha(q['source_path']);x0,y0,x1,y1=q['box'];pixels=rgb[y0:y1,x0:x1];assert sha(q['crop_path'])==q['crop_sha256'];np.testing.assert_array_equal(np.asarray(Image.open(q['crop_path'])),pixels);assert hashlib.sha256(pixels.tobytes()).hexdigest()==q['RGB_pixel_sha256'];pixelchecks+=1
for i,(c,m) in enumerate(zip(C+Q,manifest)):
 candidate=i<16;assert m['index']==c['key'] and m['candidate']==candidate and m['source']==c['source'] and m['reference_kind']==c['reference_kind'];gray=np.asarray(Image.open(c['crop_path']).convert('L'));mask=np.ones(gray.shape,dtype=bool) if candidate else np.asarray(Image.open(c['mask_path']))==255;X={}
 for kind,bands in (('coarse',8),('fine',16)):
  expected,view=scalar(gray,mask,bands);fk='case_'+str(i).zfill(2)+'_'+kind;assert m['feature_keys'][kind]==fk;actual=F[fk];delta=float(np.max(np.abs(actual-expected)));maximum=max(maximum,delta);assert delta<=5e-15;scalarchecks+=1;X[kind]=expected
  if not candidate:assert np.array_equal(actual,original[c['original_feature_keys'][kind]])
 assert m['T']==len(X['coarse']) and (m['T']==16 if candidate else True) and m['view_pixel_sha256']==hashlib.sha256(view.tobytes()).hexdigest();target=[] if candidate else [mapping[n] for n in c['target_codepoints']];assert m['target_codepoints']==[alphabet[n] for n in target];rows[c['key']]=dict(role=c['source'],candidate=candidate,target=target,X=X)
saved=np.load(r['model_path']);assert sha(r['model_path'])==r['endpoint_sha256'];arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');P={a:{k:saved[a+'_'+k] for k in ('W1','W2')} for a in arms};outputs=[json.loads(z) for z in (O/'outputs.jsonl').read_text(encoding='utf-8').splitlines()];assert len(outputs)==160 and [(z['arm'],z['mode'],z['index']) for z in outputs]==[(a,m,k) for a in arms for m in ('greedy','beam32') for k in rows];old=[json.loads(z) for z in Path('results/E172/v1/final_outputs.jsonl').read_text(encoding='utf-8').splitlines()];oldmap={(z['arm'],z['mode'],z['index']):z for z in old};graphs=bounds=replays=0
for i,z in enumerate(outputs,1):
 row=rows[z['index']];X=row['X'][z['arm'].rsplit('_',1)[1]];hidden=np.tanh(X@P[z['arm']]['W1']);log=np.column_stack((hidden,np.ones(len(hidden))))@P[z['arm']]['W2'];pred=[mapping[k] for k in z['predicted_codepoints']];assert z['role']==row['role'] and z['candidate']==row['candidate'] and z['reference_kind']==('empty_hypothesis_not_gold' if row['candidate'] else 'unchanged_documentary_training_target') and z['target_codepoints']==[alphabet[k] for k in row['target']] and z['target_length']==len(row['target']) and z['decoded_length']==len(pred) and z['edit_errors']==distance(row['target'],pred);reference=graph_probability(log,row['target']);selected=graph_probability(log,pred);empty=graph_probability(log,[]);assert abs(z['reference_CTC_loss']+reference)<=1e-8 and abs(z['exact_selected_log_probability']-selected)<=1e-8 and abs(z['exact_empty_log_probability']-empty)<=1e-8 and abs(z['selected_minus_empty_log_probability']-(selected-empty))<=1e-8;graphs+=3
 if z['mode']=='greedy':assert pred==greedy(log) and z['beam'] is None
 else:
  beam=prefix_beam_export32(log,32);equal_recomputed(z['beam'],beam);assert pred==beam['labels']
  for h in beam['hypotheses']:assert h['stored_log_probability']<=graph_probability(log,h['labels'])+1e-8;bounds+=1
 if not row['candidate']:
  previous=oldmap[z['arm'],z['mode'],z['index']].copy();previous.pop('subset');current={k:v for k,v in z.items() if k not in ('candidate','reference_kind','exact_empty_log_probability','selected_minus_empty_log_probability')};assert current==previous;replays+=1
 if i%40==0:print(dict(outputs_verified=i,total=160,seconds=time.perf_counter()-start),flush=True)
metrics=[]
for a in arms:
 for mode in ('greedy','beam32'):
  selected=[z for z in outputs if z['arm']==a and z['mode']==mode and z['candidate']];eligible=[z for z in selected if annotation[z['index']]['apparently_writing_free_paper']];metrics.append(dict(arm=a,mode=mode,candidate_cases=len(selected),candidate_nonempty=sum(z['decoded_length']>0 for z in selected),provisionally_writing_free_cases=len(eligible),provisionally_writing_free_nonempty=sum(z['decoded_length']>0 for z in eligible),provisional_refusal_assessable=bool(eligible),true_false_text_rate_estimated=False))
assert load(O/'metrics.json')==metrics;counts={k:sum(z[k] for z in annotation.values()) for k in fields};assert load(O/'annotation_counts.json')==counts;assert load(O/'summary.json')==dict(candidates=16,positive_controls=4,outputs=160,positive_replays=32,primary_correctness_prediction_pass=True,annotation_gold=False,model_updates=0,thresholds_selected=0,CAL_native_FINAL_unselected_author_test_exposed=False,endpoint_unchanged=True);prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=141,pixel_crops_verified=pixelchecks,annotations_verified=16,annotation_commit_precedes_inference=True,scalar_features_verified=scalarchecks,maximum_feature_difference=maximum,outputs_verified=160,positive_replays_verified=replays,graph_probabilities=graphs,pruned_bounds=bounds,metrics_verified=8,prior_unique_hash_checks=len(prior),model_updates=0,gold_labels_certified=False));print(load(O/'validation.json'),flush=True)
