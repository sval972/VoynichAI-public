"""Frozen phase 2: all annotated natural corners and four exact practice replays."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,time,hashlib,subprocess
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.line_ctc_control import features
from src.imaging.finer_bands import finer_features
from src.imaging.export_ctc32 import score32,encode32
from src.imaging.native_checkpoint_io import native_verified_npz
from src.imaging.ctc_numpy import loss_gradient
from src.imaging.export_ctc32 import forward32
from src.imaging.page_corner_controls import check_annotation

O=Path('results/E175/v1');r=load('data/metadata/E175_preregistration.json');assert not (O/'outputs.jsonl').exists() and not (O/'features.npz').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
started=time.perf_counter();started_utc=datetime.now(timezone.utc).isoformat();freeze=load(O/'annotation_freeze.json');assert sha(freeze['annotations_path'])==freeze['annotations_sha256'] and sha(O/'crop_manifest.json')==freeze['crop_manifest_sha256'];commit=load('logs/E175_annotation_freeze_commit.json');assert commit['annotations_sha256']==freeze['annotations_sha256'] and commit['no_candidate_outputs_before_commit'];base=['git','-c','safe.directory='+Path.cwd().as_posix()];check=subprocess.run(base+['show',commit['head']+':'+freeze['annotations_path']],capture_output=True,check=True);assert hashlib.sha256(check.stdout).hexdigest()==freeze['annotations_sha256']
A=load(O/'annotations.json');C=load(O/'crop_manifest.json');Q=load(O/'positive_control_manifest.json');assert len(A)==len(C)==16 and len(Q)==4
for a,c in zip(A,C):assert a['key']==c['key'] and a['crop_sha256']==c['crop_sha256']==sha(c['crop_path']);check_annotation(a['annotation'])
F=np.load('results/E172/v1/features.npz');saved=np.load(r['model_path']);arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');P={a:{k:saved[a+'_'+k] for k in ('W1','W2')} for a in arms};rows=[];archives={};manifest=[]
for c in C+Q:
 with Image.open(c['crop_path']) as im:gray=np.asarray(im.convert('L'))
 mask=np.ones(gray.shape,dtype=bool) if c in C else np.asarray(Image.open(c['mask_path']))==255
 coarse,view=features(gray,mask);fine,second=finer_features(gray,mask);assert np.array_equal(view,second);X={'coarse':coarse,'fine':fine};fkeys={kind:'case_'+str(len(rows)).zfill(2)+'_'+kind for kind in X}
 for kind in X:archives[fkeys[kind]]=X[kind]
 candidate=c in C;target=[] if candidate else encode32(c['target_codepoints'])
 if candidate:assert len(coarse)==16
 else:
  for kind in X:assert np.array_equal(X[kind],F[c['original_feature_keys'][kind]])
 rows.append(dict(index=c['key'],role=c['source'],X=X,target_labels=target,candidate=candidate));manifest.append(dict(index=c['key'],source=c['source'],candidate=candidate,T=len(coarse),target_codepoints=[] if candidate else c['target_codepoints'],reference_kind=c['reference_kind'],feature_keys=fkeys,view_pixel_sha256=hashlib.sha256(view.tobytes()).hexdigest()))
native_verified_npz(O/'features.npz',archives);dump(O/'evaluation_manifest.json',manifest);dump(O/'pre_evaluation_freeze.json',dict(endpoint_sha256=sha(r['model_path']),annotation_sha256=freeze['annotations_sha256'],annotation_commit=commit['head'],model_updates=0));old=[json.loads(z) for z in Path('results/E172/v1/final_outputs.jsonl').read_text(encoding='utf-8').splitlines()];oldmap={(z['arm'],z['mode'],z['index']):z for z in old};outputs=[];replays=0
with (O/'outputs.jsonl').open('x',encoding='utf-8') as f:
 for a in arms:
  for mode in ('greedy','beam32'):
   for row in rows:
    original=dict(arm=a,**score32(dict(index=row['index'],role=row['role'],features=row['X'][a.rsplit('_',1)[1]],target_labels=row['target_labels']),P[a],mode))
    if not row['candidate']:
     previous=oldmap[a,mode,row['index']].copy();previous.pop('subset');assert original==previous;replays+=1
    logits=forward32(row['X'][a.rsplit('_',1)[1]],P[a])[0];empty=-loss_gradient(logits,[])[0];out=dict(**original,candidate=row['candidate'],reference_kind='empty_hypothesis_not_gold' if row['candidate'] else 'unchanged_documentary_training_target',exact_empty_log_probability=empty,selected_minus_empty_log_probability=original['exact_selected_log_probability']-empty);outputs.append(out);f.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
    if len(outputs)%20==0:print(dict(outputs=len(outputs),total=160,seconds=time.perf_counter()-started),flush=True)
    assert time.perf_counter()-started<1800,'Time cap reached after completed output; preserve partial run'
annotation={z['key']:z['annotation'] for z in A};metrics=[]
for a in arms:
 for mode in ('greedy','beam32'):
  selected=[z for z in outputs if z['arm']==a and z['mode']==mode and z['candidate']];eligible=[z for z in selected if annotation[z['index']]['apparently_writing_free_paper']];metrics.append(dict(arm=a,mode=mode,candidate_cases=len(selected),candidate_nonempty=sum(z['decoded_length']>0 for z in selected),provisionally_writing_free_cases=len(eligible),provisionally_writing_free_nonempty=sum(z['decoded_length']>0 for z in eligible),provisional_refusal_assessable=bool(eligible),true_false_text_rate_estimated=False))
dump(O/'metrics.json',metrics);dump(O/'annotation_counts.json',{k:sum(z['annotation'][k] for z in A) for k in ('visible_writing_or_marks','edge_binding_or_outside_paper','faint_or_undecidable','apparently_writing_free_paper')});dump(O/'summary.json',dict(candidates=16,positive_controls=4,outputs=len(outputs),positive_replays=replays,primary_correctness_prediction_pass=len(outputs)==160 and replays==32,annotation_gold=False,model_updates=0,thresholds_selected=0,CAL_native_FINAL_unselected_author_test_exposed=False,endpoint_unchanged=sha(r['model_path'])==r['endpoint_sha256']));dump(O/'execution.json',dict(started_utc=started_utc,finished_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(load(O/'summary.json'))
