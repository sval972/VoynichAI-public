from pathlib import Path
from datetime import datetime,timezone
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import sys,subprocess,itertools,math
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path.cwd()))
from src.imaging.ctc_numpy import loss_gradient
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E145/v1');r=load('data/metadata/E145_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
x=subprocess.run([sys.executable,'-m','unittest','tests.test_line_ctc_control','tests.test_ctc_numpy','tests.test_qualified_lines'],capture_output=True,text=True);assert x.returncode==0 and 'Ran 36 tests' in x.stderr
alphabet=[None,32]+list(range(0x5d0,0x5eb))+[0xfb4f];mapping={c:k for k,c in enumerate(alphabet) if c is not None};contract=load('results/E143/v1/line_contract.json');manifest=load(O/'view_manifest.json');stored=np.load(O/'features.npz');image=Image.open('data/raw/E083_sources/biblia_sample1.jpg');rows=[]
for c in contract:
 if not c['eligibility']['eligible']:continue
 i=c['index'];m=next(z for z in manifest if z['index']==i);raw=np.array(image.crop(c['original_rectangle']).convert('L'));mask=np.array(Image.open(c['mask_path']))!=0;raw[~mask]=255;h,w=raw.shape;width=round(32*w/h);view=Image.fromarray(raw).resize((width,32),Image.Resampling.BILINEAR).transpose(Image.Transpose.FLIP_LEFT_RIGHT);assert np.array_equal(np.array(view),np.array(Image.open(m['path']))) and sha(m['path'])==m['sha256'];ink=1-np.array(view,dtype=float)/255;T=(width+1)//2;X=np.zeros((T,41));X[:,-1]=1
 for t in range(T):
  for context in range(-2,3):
   q=t+context
   if q<0 or q>=T:continue
   for b in range(8):
    values=ink[4*b:4*b+4,2*q:min(2*q+2,width)];X[t,8*(context+2)+b]=float(values.sum())/8
 assert np.allclose(X,stored[f'line_{i:03d}'],atol=2e-16,rtol=0);target=[mapping[n] for n in c['eligibility']['codepoints']];assert m['target_labels']==target and m['T']==T and m['min_steps']==len(target)+sum(a==b for a,b in zip(target,target[1:]));rows.append(dict(index=i,role=c['role'],X=stored[f'line_{i:03d}'],target=target))
fit=[z for z in rows if z['role']=='fit'];dev=[z for z in rows if z['role']=='development'];donors={z['index']:fit[(k+1)%19] for k,z in enumerate(fit)};pf=load(O/'preflight.json');assert pf['feasible'] and pf['cyclic_donors']=={str(k):v['index'] for k,v in donors.items()};epochs=load(O/'training_epochs.json');checkpoints=load(O/'checkpoint_manifest.json');assert len(epochs)==60 and [c['epoch'] for c in checkpoints]==list(range(0,61,5));W0=np.random.default_rng(20261002).normal(0,.01,(41,30));weights={a:W0.copy() for a in ('paired','mispaired')};moments={a:np.zeros_like(W0) for a in weights};squares={a:np.zeros_like(W0) for a in weights};steps=0
for cp in checkpoints:assert sha(cp['path'])==cp['sha256'] and cp['equal_steps'] and cp['steps_per_arm']==19*cp['epoch']
initial=np.load(checkpoints[0]['path']);assert np.array_equal(initial['paired_W'],W0) and np.array_equal(initial['mispaired_W'],W0)
for epoch,rec in enumerate(epochs,1):
 order=np.random.default_rng(20261002+epoch).permutation(19);assert rec['epoch']==epoch and rec['source_order']==[fit[int(k)]['index'] for k in order];objective={a:[] for a in weights};norms={a:[] for a in weights}
 for k in order:
  row=fit[int(k)];steps+=1
  for arm in weights:
   target=row['target'] if arm=='paired' else donors[row['index']]['target'];loss,g=loss_gradient(row['X']@weights[arm],target);objective[arm].append(loss/len(target));gradient=row['X'].T@g/len(target);norm=math.sqrt(float(np.sum(gradient*gradient)));norms[arm].append(norm)
   if norm>5:gradient*=5/norm
   moments[arm]=moments[arm]*.9+gradient*.1;squares[arm]=squares[arm]*.999+gradient**2*.001;weights[arm]-=.03*(moments[arm]/(1-.9**steps))/(np.sqrt(squares[arm]/(1-.999**steps))+1e-8)
 assert rec['steps_per_arm']==steps
 for a in weights:assert abs(float(np.mean(objective[a]))-rec['online_preupdate_objective_mean'][a])<1e-8 and abs(max(norms[a])-rec['max_preclip_gradient_norm'][a])<1e-8
 if epoch%5==0:
  cp=next(c for c in checkpoints if c['epoch']==epoch);v=np.load(cp['path']);assert rec['created_utc']<=cp['created_utc']
  for arm in weights:
   assert np.allclose(weights[arm],v[arm+'_W'],atol=1e-8,rtol=1e-8) and np.allclose(moments[arm],v[arm+'_m'],atol=1e-8,rtol=1e-8) and np.allclose(squares[arm],v[arm+'_v'],atol=1e-8,rtol=1e-8) and int(v[arm+'_steps'])==steps
# Independent greedy run compression and full matrix edit distance.
def predict(X,W):return [k for k,group in itertools.groupby(np.argmax(X@W,axis=1).tolist()) if k!=0]
def distance(a,b):
 D=np.zeros((len(a)+1,len(b)+1),dtype=int);D[:,0]=np.arange(len(a)+1);D[0,:]=np.arange(len(b)+1)
 for i in range(1,len(a)+1):
  for j in range(1,len(b)+1):D[i,j]=min(D[i-1,j]+1,D[i,j-1]+1,D[i-1,j-1]+(a[i-1]!=b[j-1]))
 return int(D[-1,-1])
outputs=load(O/'final_outputs.json');initialouts=load(O/'initial_outputs.json');assert len(outputs)==130 and len(initialouts)==42
for out in initialouts+outputs:
 row=next(z for z in rows if z['index']==out['index']);W=W0 if 'arm' not in out else np.load(checkpoints[-1]['path'])[out['arm']+'_W'];X=row['X'].copy()
 if out['blank_image']:X[:,:-1]=0
 pred=predict(X,W);expected=[alphabet[k] for k in pred];target=[alphabet[k] for k in row['target']];assert expected==out['predicted_codepoints'] and target==out['target_codepoints'] and distance(target,expected)==out['edit_errors'] and out['target_length']==len(target) and out['predicted_length']==len(expected);loss,_=loss_gradient(X@W,row['target']);assert abs(loss-out['CTC_loss'])<1e-8
s=load(O/'summary.json');assert s['epochs_completed']==60 and s['steps_per_arm']==1140
for arm in weights:
 for role,key,view in [('fit','fit','actual'),('development','development','actual'),('development','blank_development','blank')]:
  subset=[z for z in outputs if z['arm']==arm and z['role']==role and z['image_view']==view];metric=s['final'][arm][key];n=sum(z['target_length'] for z in subset);e=sum(z['edit_errors'] for z in subset);assert metric['target_codepoints']==n and metric['edit_errors']==e and metric['CER']==e/n and metric['exact_lines']==sum(z['edit_errors']==0 for z in subset)
for role in ('fit','development'):
 subset=[z for z in initialouts if z['role']==role];n=sum(z['target_length'] for z in subset);e=sum(z['edit_errors'] for z in subset);metric=s['initial'][role];assert metric==load(O/'initial_metrics.json')[role] and metric['target_codepoints']==n and metric['edit_errors']==e and metric['CER']==e/n
for rec in epochs:
 if 'original_fit_metrics' not in rec:continue
 cp=next(c for c in checkpoints if c['epoch']==rec['epoch']);v=np.load(cp['path'])
 for arm in weights:
  errors=sum(distance(z['target'],predict(z['X'],v[arm+'_W'])) for z in fit);metric=rec['original_fit_metrics'][arm];assert metric['edit_errors']==errors and metric['CER']==errors/312
assert s['final']['paired']['development']['edit_errors']==329 and s['final']['mispaired']['development']['edit_errors']==333 and s['final']['paired']['blank_development']['edit_errors']==343 and s['primary_image_dependence_prediction_pass'];assert r['frozen_utc']<checkpoints[0]['created_utc'] and checkpoints[-1]['created_utc']<load(O/'execution.json')['created_utc'];assert load(O/'execution.json')['seconds']<600
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),fixture_tests=36,independent_preprocessed_views=42,balanced_epochs_replayed=60,weight_updates_replayed=2280,checkpoint_states_checked=13,outputs_recomputed=172,source_targets_unchanged=True,prior_unique_hash_checks=len(prior),native_test_used=False));print(load(O/'validation.json'))
