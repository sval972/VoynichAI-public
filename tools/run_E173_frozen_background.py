"""E173 fixed background diagnosis; no fitting or threshold selection."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,time,hashlib
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.imaging.background_controls import background,FAMILIES
from src.imaging.line_ctc_control import features,encode
from src.imaging.finer_bands import finer_features
from src.imaging.nonlinear_ctc import forward
from src.imaging.nonlinear_scores import score_example
from src.imaging.frozen_emission_audit30 import emission_audit
from src.imaging.native_checkpoint_io import native_verified_npz
from tools.source2_verification_helpers import graph_probability,near

O=Path('results/E173/v1');r=load('data/metadata/E173_preregistration.json');assert not (O/'matrix_audits.jsonl').exists();assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
old={(z['arm'],z['mode'],z['index']):z for z in [json.loads(s) for s in Path('results/E169/v3/final_outputs.jsonl').read_text(encoding='utf-8').splitlines()] if z['role'].endswith('background')}
assert len(old)==640
freeze=load('results/E169/v3/final_model_freeze.json');saved=np.load(freeze['model_path']);assert sha(freeze['model_path'])==r['endpoint_sha256'];arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');P={a:{k:saved[a+'_'+k].copy() for k in ('W1','W2')} for a in arms}
nulls=[]
for T in (40,80,160,320):
 for family in FAMILIES:
  for A in (0,8,24,64):nulls.append((f'background:{T}:{family}:{A}',T,family,A,background(T,family,A)))
for T in (40,80,160,320):
 for A in (0,8,24,64):
  seed=169000+10000*T+A;gray=np.clip(np.rint(np.random.default_rng(seed).normal(255-A,A,(32,2*T))),0,255).astype(np.uint8);nulls.append((f'prospective_Gaussian:{T}:{A}',T,'prospective_Gaussian',A,gray))
assert len(nulls)==80
(O/'emissions').mkdir();started=time.perf_counter();audits=[];outputs=[];maxdiff=0.;boundcount=0
with (O/'matrix_audits.jsonl').open('x',encoding='utf-8') as af,(O/'outputs.jsonl').open('x',encoding='utf-8') as of:
 for arm in arms:
  for index,T,family,A,gray in nulls:
   kind=arm.rsplit('_',1)[1];mask=np.ones_like(gray,bool);X=(features(gray,mask)[0] if kind=='coarse' else finer_features(gray,mask)[0]);a=forward(X,P[arm])[0];audit=emission_audit(a);role='prospective_Gaussian_background' if family=='prospective_Gaussian' else 'reused_letter_free_background';empty=graph_probability(a,[])
   delta=max(abs(graph_probability(a,[k])-empty-audit['singleton_log_ratios'][k-1]) for k in range(1,30));maxdiff=max(maxdiff,delta);assert delta<=1e-8
   path=O/'emissions'/f'{len(audits):03d}.npz';native_verified_npz(path,{'logits':a})
   record=dict(arm=arm,index=index,role=role,T=T,family=family,amplitude=A,raster_sha256=hashlib.sha256(gray.tobytes()).hexdigest(),features_sha256=hashlib.sha256(X.tobytes()).hexdigest(),emission_path=path.as_posix(),emission_sha256=sha(path),**{k:v for k,v in audit.items() if k!='T'});selected=[]
   for mode in ('greedy','beam32'):
    out=dict(arm=arm,**score_example(dict(index=index,role=role,features=X,target_labels=[]),P[arm],mode));before=old[arm,mode,index];near(out,before);pred=encode(out['predicted_codepoints']);exact=graph_probability(a,pred);assert abs(exact-out['exact_selected_log_probability'])<=1e-8
    if out['beam'] is not None:
     for h in out['beam']['hypotheses']:assert h['stored_log_probability']<=graph_probability(a,h['labels'])+1e-8;boundcount+=1
    selected.append(dict(mode=mode,predicted_labels=pred,decoded_length=len(pred),exact_selected_log_probability=exact,selected_minus_empty_log_probability=exact-empty));outputs.append(out);of.write(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n');of.flush()
   record['selected_transcripts']=selected;audits.append(record);af.write(json.dumps(record,separators=(',',':'))+'\n');af.flush();dump(O/'progress.json',dict(matrices=len(audits),total=320,outputs=len(outputs),seconds=time.perf_counter()-started))
   if len(audits)%20==0:print(dict(matrices=len(audits),outputs=len(outputs),seconds=time.perf_counter()-started),flush=True)
   if time.perf_counter()-started>=1800:break
  if time.perf_counter()-started>=1800:break
metrics=[]
for arm in arms:
 S=[z for z in audits if z['arm']==arm]
 def pick(z,mode):return next(t for t in z['selected_transcripts'] if t['mode']==mode)
 metrics.append(dict(arm=arm,constructions=len(S),all_frame_blank=sum(z['all_frames_argmax_blank'] for z in S),greedy_nonempty=sum(pick(z,'greedy')['decoded_length']>0 for z in S),beam_nonempty=sum(pick(z,'beam32')['decoded_length']>0 for z in S),positive_singleton=sum(z['maximum_singleton_log_ratio']>0 for z in S),positive_singleton_despite_all_frame_blank=sum(z['maximum_singleton_log_ratio']>0 and z['all_frames_argmax_blank'] for z in S),beam_exact_beats_empty=sum(pick(z,'beam32')['selected_minus_empty_log_probability']>0 for z in S)))
full=len(audits)==320 and len(outputs)==640;dump(O/'metrics.json',metrics);dump(O/'summary.json',dict(full_completed=full,matrices=len(audits),outputs=len(outputs),singleton_ratios=29*len(audits),maximum_singleton_graph_difference=maxdiff,pruned_bounds=boundcount,primary_audit_prediction_pass=full,model_updates=0,thresholds_selected=0,new_source_or_closed_content=False))
dump(O/'execution.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(load(O/'summary.json'),flush=True)
