"""Independently reconstruct E173 emissions, intervals, paths and complete ledgers."""
from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,json,time,hashlib,itertools,subprocess
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
from tools.source2_verification_helpers import graph_probability,greedy,near
from src.imaging.ctc_prefix_beam import prefix_beam

O=Path('results/E173/v1');assert not (O/'validation.json').exists();r=load('data/metadata/E173_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h,p
q=subprocess.run([sys.executable,'-m','unittest',*r['fixture_modules']],capture_output=True,text=True);assert q.returncode==0 and 'Ran 22 tests' in q.stderr
freeze=load('results/E169/v3/final_model_freeze.json');saved=np.load(freeze['model_path']);assert sha(freeze['model_path'])==r['endpoint_sha256'];arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');P={a:{k:saved[a+'_'+k] for k in ('W1','W2')} for a in arms};assert all(int(saved[a+'_steps'])==38400 for a in arms)
old={(z['arm'],z['mode'],z['index']):z for z in [json.loads(s) for s in Path('results/E169/v3/final_outputs.jsonl').read_text(encoding='utf-8').splitlines()] if z['role'].endswith('background')};assert len(old)==640
A=[json.loads(s) for s in (O/'matrix_audits.jsonl').read_text().splitlines()];outputs=[json.loads(s) for s in (O/'outputs.jsonl').read_text(encoding='utf-8').splitlines()];s=load(O/'summary.json');assert len(A)==320 and len(outputs)==640 and s['full_completed'];outputmap={(z['arm'],z['mode'],z['index']):z for z in outputs};assert len(outputmap)==640
families=('constant','horizontal_ramp','vertical_ramp','Gaussian_noise');keys=[f'background:{T}:{f}:{amp}' for T in (40,80,160,320) for f in families for amp in (0,8,24,64)]+[f'prospective_Gaussian:{T}:{amp}' for T in (40,80,160,320) for amp in (0,8,24,64)]
assert [(z['arm'],z['index']) for z in A]==[(arm,k) for arm in arms for k in keys]
assert [(z['arm'],z['index'],z['mode']) for z in outputs]==[(arm,k,mode) for arm in arms for k in keys for mode in ('greedy','beam32')]
assert len(list((O/'emissions').glob('*.npz')))==320;started=time.perf_counter();maxscalar=0.;maxinterval=0.;maxgraph=0.;bounds=0;ratios=0
alphabet=[None,32]+list(range(1488,1515))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None}

def raw_gray(index):
 p=index.split(':');T=int(p[1]);amp=int(p[-1]);f=p[2] if p[0]=='background' else 'prospective_Gaussian';shape=(32,2*T)
 if f=='constant':v=np.ones(shape)*(255-amp)
 elif f=='horizontal_ramp':v=np.broadcast_to(np.linspace(255-2*amp,255,2*T)[None,:],shape)
 elif f=='vertical_ramp':v=np.broadcast_to(np.linspace(255-2*amp,255,32)[:,None],shape)
 else:
  seed=(156000+10000*T+100*families.index(f)+amp) if p[0]=='background' else 169000+10000*T+amp
  v=np.random.default_rng(seed).normal(255-amp,amp,shape)
 return np.clip(np.rint(v),0,255).astype(np.uint8)

def scalar_features(gray,bands):
 view=np.asarray(Image.fromarray(gray).resize((gray.shape[1],32),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT));ink=1-view.astype(float)/255;T=gray.shape[1]//2;B=np.empty((T,bands))
 for t in range(T):
  for b in range(bands):B[t,b]=sum(float(ink[y,x]) for y in range(b*32//bands,(b+1)*32//bands) for x in (2*t,2*t+1))/(64//bands)
 X=np.ones((T,5*bands+1));X[:,:-1]=0
 for t in range(T):
  for j,offset in enumerate(range(-2,3)):
   if 0<=t+offset<T:X[t,j*bands:(j+1)*bands]=B[t+offset]
 return X

for n,z in enumerate(A):
 gray=raw_gray(z['index']);assert hashlib.sha256(gray.tobytes()).hexdigest()==z['raster_sha256'];kind=z['arm'].rsplit('_',1)[1];X=scalar_features(gray,8 if kind=='coarse' else 16)
 # Scalar accumulation can differ in its final bit; compare emissions numerically.
 h=np.tanh(np.dot(X,P[z['arm']]['W1']));a=np.dot(np.concatenate((h,np.ones((len(h),1))),axis=1),P[z['arm']]['W2']);file=z['emission_path'];assert file==(O/'emissions'/f'{n:03d}.npz').as_posix() and sha(file)==z['emission_sha256'];F=np.load(file);assert F.files==['logits'];stored=F['logits'];d=float(np.max(np.abs(a-stored)));maxscalar=max(maxscalar,d);assert d<=1e-10
 # Match the stored feature digest by the original reduction order, then verify it against scalar sums.
 ink=1-gray[:,::-1].astype(float)/255;bands=8 if kind=='coarse' else 16;B=ink.reshape(bands,32//bands,len(a),2).mean(axis=(1,3)).T;pad=np.pad(B,((2,2),(0,0)));vector=np.column_stack([pad[j:j+len(a)] for j in range(5)]+[np.ones(len(a))]);assert np.max(np.abs(X-vector))<=5e-15 and hashlib.sha256(vector.tobytes()).hexdigest()==z['features_sha256']
 a=stored;path=a.argmax(axis=1).tolist();g=[int(k) for k,group in itertools.groupby(path) if k];N=sum(k!=0 for k in path);R=sum(path[t]==path[t-1] and path[t]!=0 for t in range(1,len(path)));assert z['argmax_path']==path and z['greedy_labels']==g and z['collapsed_length']==N-R==len(g) and z['nonblank_argmax_frames']==N and z['adjacent_equal_nonblank_pairs']==R and z['all_frames_argmax_blank']==(N==0)
 margins=a[:,0]-np.max(a[:,1:],axis=1);assert abs(float(margins.min())-z['minimum_blank_minus_best_other'])<=1e-12 and abs(float(margins.max())-z['maximum_blank_minus_best_other'])<=1e-12;empty=graph_probability(a,[]);assert abs(empty-z['empty_log_probability'])<=1e-8
 triangle=np.triu_indices(len(a));interval=[]
 for k in range(1,30):
  prefix=np.concatenate(([0.],np.cumsum(a[:,k]-a[:,0])));runs=prefix[1:][None,:]-prefix[:-1][:,None];value=float(np.logaddexp.reduce(runs[triangle]));graph=graph_probability(a,[k])-empty;maxinterval=max(maxinterval,abs(value-z['singleton_log_ratios'][k-1]));maxgraph=max(maxgraph,abs(graph-z['singleton_log_ratios'][k-1]));assert abs(value-z['singleton_log_ratios'][k-1])<=1e-8 and abs(graph-z['singleton_log_ratios'][k-1])<=1e-8;interval.append(value);ratios+=1
 assert z['maximum_singleton_label']==int(np.argmax(z['singleton_log_ratios']))+1 and z['maximum_singleton_log_ratio']==max(z['singleton_log_ratios']) and z['positive_singleton_labels']==[k+1 for k,v in enumerate(z['singleton_log_ratios']) if v>0]
 for mode in ('greedy','beam32'):
  out=outputmap[z['arm'],mode,z['index']];near(out,old[z['arm'],mode,z['index']]);pred=[mapping[c] for c in out['predicted_codepoints']];exact=graph_probability(a,pred);assert abs(exact-out['exact_selected_log_probability'])<=1e-8 and abs(empty+out['reference_CTC_loss'])<=1e-8
  selected=next(t for t in z['selected_transcripts'] if t['mode']==mode);assert selected['predicted_labels']==pred and selected['decoded_length']==len(pred) and abs(selected['exact_selected_log_probability']-exact)<=1e-8 and abs(selected['selected_minus_empty_log_probability']-(exact-empty))<=1e-8
  if mode=='greedy':assert pred==g and out['beam'] is None
  else:
   beam=prefix_beam(a,32);assert beam==out['beam']
   for b in beam['hypotheses']:assert b['stored_log_probability']<=graph_probability(a,b['labels'])+1e-8;bounds+=1
 if (n+1)%40==0:print(dict(matrices_verified=n+1,total=320,seconds=time.perf_counter()-started),flush=True)
metrics=[]
for arm in arms:
 rows=[z for z in A if z['arm']==arm]
 def mode(z,m):return next(t for t in z['selected_transcripts'] if t['mode']==m)
 metrics.append(dict(arm=arm,constructions=len(rows),all_frame_blank=sum(z['all_frames_argmax_blank'] for z in rows),greedy_nonempty=sum(mode(z,'greedy')['decoded_length']>0 for z in rows),beam_nonempty=sum(mode(z,'beam32')['decoded_length']>0 for z in rows),positive_singleton=sum(z['maximum_singleton_log_ratio']>0 for z in rows),positive_singleton_despite_all_frame_blank=sum(z['maximum_singleton_log_ratio']>0 and z['all_frames_argmax_blank'] for z in rows),beam_exact_beats_empty=sum(mode(z,'beam32')['selected_minus_empty_log_probability']>0 for z in rows)))
assert load(O/'metrics.json')==metrics and s['singleton_ratios']==ratios==9280 and s['matrices']==320 and s['outputs']==640 and s['model_updates']==s['thresholds_selected']==0 and not s['new_source_or_closed_content'] and s['primary_audit_prediction_pass'] and s['pruned_bounds']==bounds and abs(s['maximum_singleton_graph_difference']-maxgraph)<=1e-10
for p,hash in load('results/LR002/report_artifact_manifest.json')['hashes'].items():assert sha(p)==hash
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=22,matrices_verified=320,source_free_scalar_features=320,outputs_verified=640,graph_singletons=ratios,independent_interval_sums=ratios,pruned_bounds=bounds,maximum_scalar_emission_difference=maxscalar,maximum_interval_difference=maxinterval,maximum_graph_difference=maxgraph,prior_unique_hash_checks=len(prior),LR002_hashes_verified=len(load('results/LR002/report_artifact_manifest.json')['hashes']),model_updates=0,thresholds_selected=0,new_source_or_closed_content=False));print(load(O/'validation.json'),flush=True)
